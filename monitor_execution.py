
import asyncio
import time

from contextlib import aclosing

from hr_assistant.services.agent_execution_service import (
    AgentExecutionService
)


async def main():

    service = AgentExecutionService()

    start = time.perf_counter()

    event_count = 0
    tool_call_count = 0
    invocation_ids = set()
    usage_records = []

    try:

        events = service.stream_events(
            user_id="user_1",
            session_id="monitor_session",
            message=(
                "Compare the leave balances of "
                "employees 101 and 102."
            )
        )

        async with aclosing(events):

            async for event in events:

                event_count += 1

                invocation_ids.add(
                    event.invocation_id
                )

                tool_call_count += len(
                    event.get_function_calls()
                )

                if (
                    event.usage_metadata
                    and not event.partial
                ):

                    usage_records.append({
                        "event_id": event.id,
                        "input_tokens": (
                            event.usage_metadata
                            .prompt_token_count
                        ),
                        "output_tokens": (
                            event.usage_metadata
                            .candidates_token_count
                        )
                    })

                if event.is_final_response():

                    text = service.extract_text(
                        event
                    )

                    if text:
                        print("Response:", text)

        print("\nExecution metrics")

        print("Events:", event_count)

        print("Tool calls:", tool_call_count)

        print(
            "Invocations:",
            invocation_ids
        )

        print(
            "Duration:",
            round(
                time.perf_counter() - start,
                2
            ),
            "seconds"
        )

        print(
            "Model usage records:",
            usage_records
        )

    finally:

        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
