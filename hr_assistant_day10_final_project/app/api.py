from __future__ import annotations

import asyncio
import hmac
import json
import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from opentelemetry.trace import get_tracer
from pydantic import BaseModel, Field
from fastapi.responses import StreamingResponse
from google.adk import Runner
from google.adk.artifacts import FileArtifactService
from google.adk.memory import SqliteMemoryService
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from app import database
from app.agents.agent import app as adk_app
from app.config import APP_NAME, ARTIFACT_DIR, DB_PATH
from app.database import decide_leave_request, list_pending_leave_requests
from app.observability import configure_tracing, safe_user_ref

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("hr_assistant.api")
tracer = configure_tracing()
bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Principal:
    user_id: str
    role: Literal["employee", "manager"]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = Field(default=None, max_length=100)


class ChatResponse(BaseModel):
    session_id: str
    response: str


class DecisionRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    comment: str | None = Field(default=None, max_length=500)


def token_map() -> dict[str, Principal]:
    mapping: dict[str, Principal] = {}
    import os

    for env_name, principal in [
        ("EMPLOYEE_101_TOKEN", Principal("101", "employee")),
        ("EMPLOYEE_102_TOKEN", Principal("102", "employee")),
        ("MANAGER_TOKEN", Principal("manager", "manager")),
    ]:
        value = os.getenv(env_name, "")
        if value:
            mapping[value] = principal
    return mapping


async def current_principal(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> Principal:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token required.")
    for known_token, principal in request.app.state.token_map.items():
        if hmac.compare_digest(known_token, credentials.credentials):
            return principal
    raise HTTPException(status_code=401, detail="Invalid bearer token.")


def require_manager(principal: Principal) -> None:
    if principal.role != "manager":
        raise HTTPException(status_code=403, detail="Manager role required.")


async def get_or_create_session(request: Request, user_id: str, session_id: str | None):
    service = request.app.state.session_service
    if session_id:
        session = await service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
        )
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found for this user.")
        return session

    return await service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
    )


def session_lock(request: Request, user_id: str, session_id: str) -> asyncio.Lock:
    key = (user_id, session_id)
    locks = request.app.state.session_locks
    if key not in locks:
        locks[key] = asyncio.Lock()
    return locks[key]


def content_text(event) -> str:
    if not event.content or not event.content.parts:
        return ""
    return "\n".join(part.text for part in event.content.parts if part.text)


async def execute_chat_turn(request: Request, user_id: str, session_id: str, message: str) -> str:
    runner: Runner = request.app.state.runner
    lock = session_lock(request, user_id, session_id)
    final_text = ""

    with tracer.start_as_current_span("hr.chat.turn") as span:
        span.set_attribute("app.user_ref", safe_user_ref(user_id))
        span.set_attribute("app.session_id", session_id)
        async with lock:
            new_message = types.Content(
                role="user",
                parts=[types.Part.from_text(text=message)],
            )
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=new_message,
            ):
                if event.is_final_response():
                    final_text = content_text(event)

            session = await request.app.state.session_service.get_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=session_id,
            )
            if session:
                await request.app.state.memory_service.add_session_to_memory(session)

    return final_text or "I could not produce a text response. Please try again."


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    session_db_url = f"sqlite+aiosqlite:///{DB_PATH.as_posix()}"
    session_service = DatabaseSessionService(db_url=session_db_url)
    await session_service.prepare_tables()

    memory_service = SqliteMemoryService(db_path=str(DB_PATH))
    artifact_service = FileArtifactService(root_dir=str(ARTIFACT_DIR))
    runner = Runner(
        app=adk_app,
        session_service=session_service,
        memory_service=memory_service,
        artifact_service=artifact_service,
    )

    app.state.session_service = session_service
    app.state.memory_service = memory_service
    app.state.artifact_service = artifact_service
    app.state.runner = runner
    app.state.token_map = token_map()
    app.state.session_locks = {}

    if not app.state.token_map:
        logger.warning("No API tokens configured. Add demo tokens to .env.")

    logger.info("HR assistant started. SQLite database: %s", DB_PATH)
    try:
        yield
    finally:
        # Runner.close() releases agent/toolset resources, including MCP stdio
        # child processes. Then close the memory connection and SQLAlchemy pool.
        await runner.close()
        await memory_service.close()
        await session_service.db_engine.dispose()
        logger.info("HR assistant resources closed.")


app = FastAPI(
    title="ADK Multi-Agent HR Assistant",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def trace_http_requests(request: Request, call_next):
    with tracer.start_as_current_span("http.request") as span:
        span.set_attribute("http.request.method", request.method)
        span.set_attribute("http.route", request.url.path)
        response = await call_next(request)
        span.set_attribute("http.response.status_code", response.status_code)
        return response


@app.get("/health")
async def health():
    return {"status": "ok", "app": APP_NAME}


@app.get("/me")
async def my_profile(principal: Principal = Depends(current_principal)):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee account required.")
    profile = database.get_employee(principal.user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return profile


@app.post("/chat", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    request: Request,
    principal: Principal = Depends(current_principal),
):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee account required.")
    session = await get_or_create_session(request, principal.user_id, body.session_id)
    try:
        response = await execute_chat_turn(
            request, principal.user_id, session.id, body.message
        )
    except Exception:
        logger.exception("Chat invocation failed user_ref=%s", safe_user_ref(principal.user_id))
        raise HTTPException(status_code=502, detail="Agent invocation failed.")
    return ChatResponse(session_id=session.id, response=response)


@app.post("/chat/stream")
async def chat_stream(
    body: ChatRequest,
    request: Request,
    principal: Principal = Depends(current_principal),
):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee account required.")
    session = await get_or_create_session(request, principal.user_id, body.session_id)
    user_id = principal.user_id
    session_id = session.id
    runner: Runner = request.app.state.runner

    async def event_stream():
        lock = session_lock(request, user_id, session_id)
        async with lock:
            try:
                new_message = types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=body.message)],
                )
                async for event in runner.run_async(
                    user_id=user_id,
                    session_id=session_id,
                    new_message=new_message,
                ):
                    text = content_text(event)
                    if text:
                        payload = {
                            "type": "agent_event",
                            "author": event.author,
                            "text": text,
                            "final": event.is_final_response(),
                        }
                        yield f"data: {json.dumps(payload)}\n\n"

                saved = await request.app.state.session_service.get_session(
                    app_name=APP_NAME,
                    user_id=user_id,
                    session_id=session_id,
                )
                if saved:
                    await request.app.state.memory_service.add_session_to_memory(saved)
                yield f"event: done\ndata: {json.dumps({'session_id': session_id})}\n\n"
            except asyncio.CancelledError:
                logger.info("SSE client disconnected user_ref=%s", safe_user_ref(user_id))
                raise
            except Exception:
                logger.exception("SSE invocation failed user_ref=%s", safe_user_ref(user_id))
                yield f"event: error\ndata: {json.dumps({'message': 'Agent invocation failed.'})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/leave-requests/mine")
async def my_leave_requests(principal: Principal = Depends(current_principal)):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee account required.")
    return database.list_employee_leave_requests(principal.user_id)


@app.get("/manager/leave-requests/pending")
async def pending_leave_requests(principal: Principal = Depends(current_principal)):
    require_manager(principal)
    return list_pending_leave_requests()


@app.post("/manager/leave-requests/{request_id}/decision")
async def manager_decision(
    request_id: int,
    body: DecisionRequest,
    principal: Principal = Depends(current_principal),
):
    require_manager(principal)
    try:
        return decide_leave_request(
            request_id=request_id,
            manager_id=principal.user_id,
            decision=body.decision,
            comment=body.comment,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
