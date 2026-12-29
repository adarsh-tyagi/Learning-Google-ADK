
import asyncio

from contextlib import aclosing

from hr_assistant.services.agent_execution_service import (
    AgentExecutionService
)


async def main():

    service = AgentExecutionService()

    try:

        events = service.stream_events(
            user_id="user_1",

            session_id="multi_agent_debug",

            message=(
                "Retrieve employee 101's department "
                "and remaining leave balance."
            )
        )

        async with aclosing(events):

            async for event in events:

                print("\n" + "=" * 50)

                print("Author:", event.author)

                print("Invocation:", event.invocation_id)

                print("Branch:", event.branch)

                for call in event.get_function_calls():

                    print("Calling:", call.name)

                    print("Arguments:", call.args)

                for response in event.get_function_responses():

                    print("Tool response:", response.name)

                    print("Result:", response.response)

                if event.actions.transfer_to_agent:

                    print(
                        "Transfer:",
                        event.actions.transfer_to_agent
                    )

                if event.actions.state_delta:

                    print(
                        "State updates:",
                        event.actions.state_delta
                    )

                if event.is_final_response():

                    text = service.extract_text(event)

                    if text:
                        print("Final text:", text)

    finally:

        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
