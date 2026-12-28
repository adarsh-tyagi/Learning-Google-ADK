
import asyncio
import uuid

from google.adk.sessions import InMemorySessionService
from google.adk.events import Event, EventActions


APP_NAME = "hr_app"


async def main():

    service = InMemorySessionService()

    session = await service.create_session(
        app_name=APP_NAME,
        user_id="user_1",
        session_id="session_1"
    )

    event = Event(
        author="system",
        invocation_id=str(uuid.uuid4()),
        actions=EventActions(
            state_delta={
                "employee_id": "101",

                "user:response_style": "concise",

                "app:company_name": "DemoCorp"
            }
        )
    )

    await service.append_event(
        session=session,
        event=event
    )

    await service.create_session(
        app_name=APP_NAME,
        user_id="user_1",
        session_id="session_2"
    )

    await service.create_session(
        app_name=APP_NAME,
        user_id="user_2",
        session_id="session_1"
    )

    for user_id, session_id in [
        ("user_1", "session_1"),
        ("user_1", "session_2"),
        ("user_2", "session_1")
    ]:

        current = await service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )

        print("\nUser:", user_id)

        print("Session:", session_id)

        print("State:", current.state)


if __name__ == "__main__":
    asyncio.run(main())
