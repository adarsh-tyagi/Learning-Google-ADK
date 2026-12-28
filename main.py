import asyncio
import json
import uuid

from hr_assistant.services.agent_execution_service import (
    AgentExecutionService
)


async def main():

    service = AgentExecutionService()

    user_id = "user_1"

    session_id = "session_1"

    print("HR Assistant — Day 4")
    print("Commands:")
    print("  /new     Create new session")
    print("  /state   Show session state")
    print("  /memory  Index current session")
    print("  /export  Export latest report")
    print("  /exit    Exit application")

    try:

        while True:

            message = await asyncio.to_thread(
                input,
                f"\n[{session_id}] You: "
            )

            message = message.strip()

            if not message:
                continue

            try:

                if message == "/exit":

                    break

                if message == "/new":

                    session_id = str(uuid.uuid4())

                    print("New session:", session_id)

                    continue

                if message == "/state":

                    state = await service.get_session_state(
                        user_id,
                        session_id
                    )

                    print(
                        json.dumps(
                            state,
                            indent=2,
                            default=str
                        )
                    )

                    continue

                if message == "/memory":

                    await service.save_session_to_memory(
                        user_id,
                        session_id
                    )

                    print("Session indexed into memory.")

                    continue

                if message == "/export":

                    path = await service.export_latest_report(
                        user_id,
                        session_id
                    )

                    print("Report exported:", path)

                    continue

                async with asyncio.timeout(60):

                    response = await service.ask(
                        user_id=user_id,
                        session_id=session_id,
                        message=message
                    )

                print("\nAssistant:", response)

            except TimeoutError:

                print("Agent request timed out.")

            except ValueError as exc:

                print("Operation failed:", exc)

            except Exception as exc:

                print(
                    "Operation failed:",
                    type(exc).__name__
                )

    finally:

        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
