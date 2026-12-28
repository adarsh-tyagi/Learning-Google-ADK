
import asyncio

from google.adk.sessions import InMemorySessionService


async def main():

    service = InMemorySessionService()

    session = await service.create_session(
        app_name="hr_app",
        user_id="user_1",
        session_id="session_1",
        state={
            "employee_id": "101",
            "department": "Engineering"
        }
    )

    print("Created session:", session.id)
    print("Initial state:", session.state)

    retrieved = await service.get_session(
        app_name="hr_app",
        user_id="user_1",
        session_id="session_1"
    )

    print("\nRetrieved state:")
    print(retrieved.state)

    sessions = await service.list_sessions(
        app_name="hr_app",
        user_id="user_1"
    )

    print("\nAvailable sessions:")

    for item in sessions.sessions:
        print(item.id)

    await service.delete_session(
        app_name="hr_app",
        user_id="user_1",
        session_id="session_1"
    )

    deleted = await service.get_session(
        app_name="hr_app",
        user_id="user_1",
        session_id="session_1"
    )

    print("\nAfter deletion:", deleted)


if __name__ == "__main__":
    asyncio.run(main())
