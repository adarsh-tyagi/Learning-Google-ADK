
import asyncio
import time

from contextlib import aclosing
from pathlib import Path

from google.adk.runners import Runner

from google.adk.agents.run_config import (
    RunConfig,
)

from google.adk.sessions import (
    DatabaseSessionService,
)

from google.genai import types

from hr_assistant.agent_factory import (
    create_hr_agent,
)

from hr_assistant.security import (
    PRINCIPALS,
    Principal,
)

from hr_assistant.plugins.monitoring_plugin import (
    MonitoringPlugin,
)

from hr_assistant.observability import (
    log_event,
)


class SessionNotFound(Exception):
    pass


class AgentExecutionService:

    APP_NAME = "hr_api"

    def __init__(
        self,
        multi_agent: bool = False,
    ):

        project_root = (
            Path(__file__).resolve().parents[2]
        )

        db_path = (
            project_root
            / "data"
            / "api_sessions.db"
        )

        db_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.session_service = DatabaseSessionService(

            db_url=(
                f"sqlite+aiosqlite:///"
                f"{db_path.as_posix()}"
            )
        )

        self.runners = {}

        self.multi_agent = multi_agent

        # Restrict concurrent executions globally.
        self.capacity = asyncio.Semaphore(2)

        # A bounded set of locks for our demo users.
        self.user_locks = {

            user_id: asyncio.Lock()

            for user_id in (
                "user_101",
                "user_102",
            )
        }

    def get_runner(
        self,
        principal: Principal,
    ) -> Runner:

        user_id = principal.user_id

        if user_id not in self.user_locks:

            raise PermissionError(
                "Unsupported API user"
            )

        if user_id not in self.runners:

            agent = create_hr_agent(

                principal=principal,

                multi_agent=self.multi_agent,
            )

            self.runners[user_id] = Runner(

                agent=agent,

                app_name=self.APP_NAME,

                session_service=(
                    self.session_service
                ),

                plugins=[
                    MonitoringPlugin()
                ],
            )

        return self.runners[user_id]

    async def create_session(
        self,
        principal: Principal,
    ):

        return await self.session_service.create_session(

            app_name=self.APP_NAME,

            user_id=principal.user_id,
        )

    async def get_session(
        self,
        principal: Principal,
        session_id: str,
    ):

        session = await self.session_service.get_session(

            app_name=self.APP_NAME,

            user_id=principal.user_id,

            session_id=session_id,
        )

        if session is None:

            raise SessionNotFound(
                "Session not found"
            )

        return session

    async def stream_events(
        self,
        principal: Principal,
        session_id: str,
        message: str,
    ):

        started = time.perf_counter()

        user_id = principal.user_id

        async with self.user_locks[user_id]:

            async with self.capacity:

                await self.get_session(
                    principal,
                    session_id,
                )

                runner = self.get_runner(
                    principal
                )

                content = types.Content(

                    role="user",

                    parts=[
                        types.Part(text=message)
                    ],
                )

                config = RunConfig(

                    max_llm_calls=8,
                )

                try:

                    async with asyncio.timeout(90):

                        async with aclosing(

                            runner.run_async(

                                user_id=user_id,

                                session_id=session_id,

                                new_message=content,

                                run_config=config,
                            )

                        ) as events:

                            async for event in events:

                                yield event

                finally:

                    log_event(

                        "invocation_finished",

                        duration_ms=round(
                            (
                                time.perf_counter()
                                - started
                            ) * 1000
                        ),
                    )

    async def chat(
        self,
        principal: Principal,
        session_id: str,
        message: str,
    ) -> dict:

        final_texts = []

        async with aclosing(

            self.stream_events(

                principal,

                session_id,

                message,
            )

        ) as events:

            async for event in events:

                if not event.is_final_response():
                    continue

                if event.partial:
                    continue

                # Avoid returning specialist
                # messages as separate final answers.
                if (
                    self.multi_agent
                    and event.author
                    != "hr_mcp_supervisor"
                ):
                    continue

                if event.content is None:
                    continue

                text = "".join(

                    part.text

                    for part in (
                        event.content.parts or []
                    )

                    if part.text
                    and not getattr(
                        part, "thought", False
                    )
                )

                if text:

                    final_texts.append(text)

        if not final_texts:

            raise RuntimeError(
                "No final agent response"
            )

        return {

            "session_id": session_id,

            "response": final_texts[-1],
        }

    async def close(self):

        try:

            for runner in self.runners.values():

                await runner.close()

        finally:

            self.runners.clear()

            await self.session_service.flush()
