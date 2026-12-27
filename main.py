
import asyncio

from hr_assistant.services.agent_execution_service import (
    AgentExecutionService
)


async def main():

    service = AgentExecutionService()

    user_id = "user_1"
    session_id = "session_1"

    print("HR Assistant")
    print("Type 'exit' to quit.")
    print("Type 'new' to create a new session.")

    session_count = 1

    try:

        while True:

            message = await asyncio.to_thread(
                input,
                "\nYou: "
            )

            message = message.strip()

            if not message:
                continue

            if message.lower() == "exit":
                break

            if message.lower() == "new":

                session_count += 1

                session_id = (
                    f"session_{session_count}"
                )

                print(
                    "New session:",
                    session_id
                )

                continue

            try:

                response = await service.ask(
                    user_id=user_id,
                    session_id=session_id,
                    message=message
                )

                print(
                    "\nAssistant:",
                    response
                )

            except Exception as exc:

                print(
                    "Agent request failed:",
                    type(exc).__name__
                )

    finally:

        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
