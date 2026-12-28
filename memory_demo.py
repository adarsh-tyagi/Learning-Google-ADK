
import asyncio
import uuid

from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.events import Event

from google.genai import types


APP_NAME = "hr_app"
USER_ID = "user_1"


async def main():

    session_service = InMemorySessionService()

    memory_service = InMemoryMemoryService()

    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id="old_session"
    )

    message_event = Event(
        author="user",
        invocation_id=str(uuid.uuid4()),

        content=types.Content(
            role="user",
            parts=[
                types.Part(
                    text=(
                        "I am planning a relocation "
                        "to Bangalore next year."
                    )
                )
            ]
        )
    )

    await session_service.append_event(
        session=session,
        event=message_event
    )

    completed_session = (
        await session_service.get_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id="old_session"
        )
    )

    await memory_service.add_session_to_memory(
        completed_session
    )

    result = await memory_service.search_memory(
        app_name=APP_NAME,
        user_id=USER_ID,
        query="relocation"
    )

    print("Matching memories:")

    for entry in result.memories:

        for part in entry.content.parts or []:

            if part.text:
                print(part.text)

    other_user_result = (
        await memory_service.search_memory(
            app_name=APP_NAME,
            user_id="user_2",
            query="relocation"
        )
    )

    print(
        "Other user's matching memories:",
        len(other_user_result.memories)
    )


if __name__ == "__main__":
    asyncio.run(main())
