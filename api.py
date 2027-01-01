
import asyncio
import json
import logging

from contextlib import (
    asynccontextmanager,
    aclosing,
)

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Request,
)

from fastapi.responses import StreamingResponse

from pydantic import BaseModel, Field

from opentelemetry import trace

from hr_assistant.api_auth import authenticate

from hr_assistant.security import Principal

from hr_assistant.observability import log_error

from hr_assistant.tracing import configure_tracing

from hr_assistant.services.api_execution_service import (
    AgentExecutionService,
    SessionNotFound,
)


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
    )

    provider = configure_tracing()

    app.state.agent_service = (
        AgentExecutionService(
            multi_agent=False
        )
    )

    try:

        yield

    finally:

        try:

            await app.state.agent_service.close()

        finally:

            provider.shutdown()


app = FastAPI(

    title="ADK HR Assistant",

    version="1.0.0",

    lifespan=lifespan,
)


class ChatRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=200,
    )

    message: str = Field(
        min_length=1,
        max_length=4000,
    )


class ChatResponse(BaseModel):

    session_id: str

    response: str


def get_service(
    request: Request,
) -> AgentExecutionService:

    return request.app.state.agent_service


@app.get("/health")
async def health():

    return {
        "status": "ok"
    }


@app.post("/sessions", status_code=201)
async def create_session(

    principal: Principal = Depends(
        authenticate
    ),

    service: AgentExecutionService = Depends(
        get_service
    ),
):

    session = await service.create_session(
        principal
    )

    return {

        "session_id": session.id,
    }


@app.get("/sessions/{session_id}")
async def read_session(

    session_id: str,

    principal: Principal = Depends(
        authenticate
    ),

    service: AgentExecutionService = Depends(
        get_service
    ),
):

    try:

        session = await service.get_session(

            principal,

            session_id,
        )

    except SessionNotFound:

        raise HTTPException(

            status_code=404,

            detail="Session not found",
        )

    return {

        "session_id": session.id,
    }


@app.post(
    "/chat",
    response_model=ChatResponse,
)
async def chat(

    body: ChatRequest,

    principal: Principal = Depends(
        authenticate
    ),

    service: AgentExecutionService = Depends(
        get_service
    ),
):

    tracer = trace.get_tracer("hr.api")

    with tracer.start_as_current_span(
        "hr.chat"
    ):

        try:

            return await service.chat(

                principal,

                body.session_id,

                body.message,
            )

        except SessionNotFound:

            raise HTTPException(

                status_code=404,

                detail="Session not found",
            )

        except TimeoutError:

            raise HTTPException(

                status_code=504,

                detail="Agent execution timed out",
            )

        except Exception as exc:

            log_error(

                "chat_failed",

                error_type=type(exc).__name__,
            )

            raise HTTPException(

                status_code=502,

                detail="Agent execution failed",
            )


def encode_sse(
    event_name: str,
    payload: dict,
) -> str:

    return (

        f"event: {event_name}\n"

        f"data: {json.dumps(payload)}\n\n"
    )


@app.post("/chat/stream")
async def chat_stream(

    body: ChatRequest,

    request: Request,

    principal: Principal = Depends(
        authenticate
    ),

    service: AgentExecutionService = Depends(
        get_service
    ),
):

    # Validate ownership before sending HTTP 200.
    try:

        await service.get_session(

            principal,

            body.session_id,
        )

    except SessionNotFound:

        raise HTTPException(

            status_code=404,

            detail="Session not found",
        )

    async def generate():

        try:

            async with aclosing(

                service.stream_events(

                    principal,

                    body.session_id,

                    body.message,
                )

            ) as events:

                async for event in events:

                    if await request.is_disconnected():
                        return

                    yield encode_sse(

                        "progress",

                        {
                            "agent": event.author
                        },
                    )

                    if (
                        event.is_final_response()
                        and not event.partial
                        and (
                            not service.multi_agent
                            or event.author
                            == "hr_mcp_supervisor"
                        )
                        and event.content
                    ):

                        text = "".join(

                            part.text

                            for part in (
                                event.content.parts
                                or []
                            )

                            if part.text

                            and not getattr(
                                part,
                                "thought",
                                False,
                            )
                        )

                        if text:

                            yield encode_sse(

                                "message",

                                {"text": text},
                            )

            yield encode_sse(
                "done",
                {"status": "completed"},
            )

        except asyncio.CancelledError:

            raise

        except TimeoutError:

            yield encode_sse(

                "error",

                {
                    "message": "Execution timed out"
                },
            )

        except Exception as exc:

            log_error(

                "stream_failed",

                error_type=type(exc).__name__,
            )

            yield encode_sse(

                "error",

                {
                    "message": "Agent execution failed"
                },
            )

    return StreamingResponse(

        generate(),

        media_type="text/event-stream",

        headers={

            "Cache-Control": "no-cache",

            "X-Accel-Buffering": "no",
        },
    )
