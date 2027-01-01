from __future__ import annotations

import asyncio

from google.adk import Runner
from google.adk.apps import App
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app import database
from app.workflows.report_workflow import report_workflow


async def main() -> None:
    database.init_db()
    app = App(name="hr_report_demo", root_agent=report_workflow)
    session_service = InMemorySessionService()
    runner = Runner(app=app, session_service=session_service)
    session = await session_service.create_session(
        app_name="hr_report_demo", user_id="101"
    )
    message = types.Content(
        role="user",
        parts=[types.Part.from_text(text="Create my employee leave report")],
    )
    try:
        async for event in runner.run_async(
            user_id="101", session_id=session.id, new_message=message
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(f"[{event.author}] {part.text}")
    finally:
        await runner.close()


if __name__ == "__main__":
    asyncio.run(main())
