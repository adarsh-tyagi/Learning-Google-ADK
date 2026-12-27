
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from hr_assistant.agent import root_agent


APP_NAME = "hr_app"
USER_ID = "user_1"
SESSION_ID = "session_1"


async def main():

    runner = InMemoryRunner(
        agent=root_agent,
        app_name=APP_NAME
    )

    try:

        await runner.session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=SESSION_ID
        )

        message = types.Content(
            role="user",
            parts=[
                types.Part(
                    text="My employee ID is 103. Remember it."
                )
            ]
        )

        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=message
        ):

            print("\n" + "=" * 50)
            print("Event ID:", event.id)
            print("Author:", event.author)
            print("Invocation:", event.invocation_id)
            print("Partial:", event.partial)

            for call in event.get_function_calls():

                print("Function call:", call.name)
                print("Arguments:", call.args)

            for response in event.get_function_responses():

                print("Function response:", response.name)
                print("Result:", response.response)

            if event.actions.state_delta:

                print(
                    "State changes:",
                    event.actions.state_delta
                )

            if event.is_final_response():

                for part in getattr(
                    event.content, "parts", []
                ) or []:

                    if part.text and not getattr(
                        part, "thought", False
                    ):

                        print("Final response:", part.text)

    finally:
        await runner.close()


if __name__ == "__main__":
    asyncio.run(main())
