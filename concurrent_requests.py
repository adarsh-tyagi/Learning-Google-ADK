import asyncio
import time

from hr_assistant.services.agent_execution_service import (
    AgentExecutionService
)


async def main():

    service = AgentExecutionService()

    try:

        start = time.perf_counter()

        results = await asyncio.gather(

            service.ask(
                user_id="user_1",
                session_id="session_1",
                message="Get details of employee 101."
            ),

            service.ask(
                user_id="user_2",
                session_id="session_1",
                message="Get leave balance of employee 102."
            )
        )

        for index, result in enumerate(results):

            print(
                f"Response {index + 1}:",
                result
            )

        print(
            "Total time:",
            time.perf_counter() - start
        )

    finally:

        await service.close()


if __name__ == "__main__":
    asyncio.run(main())