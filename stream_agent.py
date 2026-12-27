
import asyncio

from google.adk.runners import InMemoryRunner
from google.adk.agents.run_config import (
    RunConfig,
    StreamingMode
)

from google.genai import types

from hr_assistant.agent import root_agent


APP_NAME = "hr_app"
USER_ID = "user_1"
SESSION_ID = "stream_session"


def extract_text(event):

    parts = getattr(event.content, "parts", None) or []

    return "".join(
        part.text
        for part in parts
        if part.text
        and not getattr(part, "thought", False)
    )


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

        run_config = RunConfig(
            streaming_mode=StreamingMode.SSE,
            max_llm_calls=5
        )

        message = types.Content(
            role="user",
            parts=[
                types.Part(
                    text="Explain our annual leave policy."
                )
            ]
        )

        printed_partial = False

        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=message,
            run_config=run_config
        ):

            text = extract_text(event)

            if event.partial and text:

                print(text, end="", flush=True)

                printed_partial = True

            elif event.is_final_response():

                if text and not printed_partial:

                    print(text, end="", flush=True)

                if text:
                    print()
                    printed_partial = False

    finally:
        await runner.close()


if __name__ == "__main__":
    asyncio.run(main())
