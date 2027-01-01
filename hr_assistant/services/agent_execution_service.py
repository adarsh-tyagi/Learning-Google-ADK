import asyncio
from collections.abc import AsyncGenerator
from contextlib import aclosing
from pathlib import Path

from google.adk.runners import Runner
from google.adk.events import Event
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.memory import InMemoryMemoryService
from google.adk.artifacts import InMemoryArtifactService

from google.genai import types
from ..agent import root_agent
from .session_service import create_session_service
from ..plugins.audit_plugin import AuditPlugin
from ..plugins.monitoring_plugin import MonitoringPlugin



class AgentExecutionService:
    def __init__(self, app_name: str = "hr_app"):
        self.app_name = app_name
        self.session_service = create_session_service()
        self.memory_service = InMemoryMemoryService()
        self.artifact_service = InMemoryArtifactService()
        
        self.runner = Runner(
            agent=root_agent,
            app_name=self.app_name,
            session_service=self.session_service,
            memory_service=self.memory_service,
            artifact_service=self.artifact_service,
            plugins=[
                AuditPlugin(), 
                MonitoringPlugin()
            ]
        )
        self._session_locks: dict[tuple[str, str],asyncio.Lock] = {}
        
    
    def _get_session_lock(
        self,
        user_id: str,
        session_id: str
    ) -> asyncio.Lock:

        key = (user_id, session_id)

        if key not in self._session_locks:

            self._session_locks[key] = asyncio.Lock()

        return self._session_locks[key]
    
    
    async def _ensure_session(
        self,
        user_id: str,
        session_id: str
    ):

        session = await self.session_service.get_session(
            app_name=self.app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        if session is None:

            session = (
                await self.session_service.create_session(
                    app_name=self.app_name,
                    user_id=user_id,
                    session_id=session_id
                )
            )

        return session
    
    
    async def stream_events(
        self,
        user_id: str,
        session_id: str,
        message: str,
        streaming: bool = False
    ) -> AsyncGenerator[Event, None]:

        lock = self._get_session_lock(
            user_id,
            session_id
        )
        
        async with lock:

            await self._ensure_session(
                user_id,
                session_id
            )

            content = types.Content(
                role="user",
                parts=[
                    types.Part(text=message)
                ]
            )
            
            run_config = RunConfig(
                streaming_mode=(
                    StreamingMode.SSE
                    if streaming
                    else StreamingMode.NONE
                ),
                max_llm_calls=10
            )
            
            events = self.runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=content,
                run_config=run_config
            )
            
            async with aclosing(events):
                async for event in events:

                    yield event
                    
    
    @staticmethod
    def extract_text(event: Event) -> str:

        parts = getattr(
            event.content,
            "parts",
            None
        ) or []

        return "".join(
            part.text
            for part in parts
            if part.text
            and not getattr(part, "thought", False)
        )
        
    
    async def ask(
        self,
        user_id: str,
        session_id: str,
        message: str
    ) -> str:

        responses = []

        events = self.stream_events(
            user_id=user_id,
            session_id=session_id,
            message=message
        )

        async with aclosing(events):

            async for event in events:

                if event.partial:
                    continue
                
                if event.author != root_agent.name:
                    continue

                if event.is_final_response():

                    text = self.extract_text(event)

                    if text:
                        responses.append(text)

        if not responses:

            raise RuntimeError(
                "Agent produced no final text response."
            )

        return "\n".join(responses)
    
    
    async def save_session_to_memory(
        self,
        user_id: str,
        session_id: str
    ):

        lock = self._get_session_lock(
            user_id,
            session_id
        )

        async with lock:

            session = await self.session_service.get_session(
                app_name=self.app_name,
                user_id=user_id,
                session_id=session_id
            )

            if session is None:

                raise ValueError("Session not found.")

            await self.memory_service.add_session_to_memory(
                session
            )
            
    
    async def get_session_state(
        self,
        user_id: str,
        session_id: str
    ) -> dict:

        lock = self._get_session_lock(
            user_id,
            session_id
        )

        async with lock:

            session = await self.session_service.get_session(
                app_name=self.app_name,
                user_id=user_id,
                session_id=session_id
            )

            if session is None:
                return {}

            return dict(session.state)
    
    
    async def export_latest_report(
        self,
        user_id: str,
        session_id: str
    ) -> Path:

        lock = self._get_session_lock(
            user_id,
            session_id
        )

        async with lock:

            session = await self.session_service.get_session(
                app_name=self.app_name,
                user_id=user_id,
                session_id=session_id
            )

            if session is None:

                raise ValueError("Session not found.")

            metadata = session.state.get("last_report")

            if not metadata:

                raise ValueError("No generated report found.")

            artifact = await self.artifact_service.load_artifact(
                app_name=self.app_name,
                user_id=user_id,
                session_id=session_id,
                filename=metadata["filename"],
                version=metadata["version"]
            )

            if artifact is None or not artifact.inline_data:

                raise ValueError(
                    "Report content is no longer available."
                )

            output_dir = (
                Path(__file__).resolve().parents[2]
                / "generated_reports"
            )

            output_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            output_file = (
                output_dir / "department_report.csv"
            )

            output_file.write_bytes(
                artifact.inline_data.data
            )

            return output_file
    
    
    async def close(self):
        await self.runner.close()

