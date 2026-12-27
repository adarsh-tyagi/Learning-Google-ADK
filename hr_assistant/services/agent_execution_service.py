import asyncio
from collections.abc import AsyncGenerator
from contextlib import aclosing

from google.adk.runners import Runner
from google.adk.events import Event
from google.adk.sessions import InMemorySessionService
from google.adk.agents.run_config import RunConfig, StreamingMode

from google.genai import types
from ..agent import root_agent


class AgentExecutionService:
    def __init__(self, app_name: str = "hr_app"):
        self.app_name = app_name
        self.session_service = InMemorySessionService()
        
        self.runner = Runner(
            agent=root_agent,
            app_name=self.app_name,
            session_service=self.session_service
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
                max_llm_calls=5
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

                if event.is_final_response():

                    text = self.extract_text(event)

                    if text:
                        responses.append(text)

        if not responses:

            raise RuntimeError(
                "Agent produced no final text response."
            )

        return "\n".join(responses)
    
    
    async def close(self):
        await self.runner.close()

