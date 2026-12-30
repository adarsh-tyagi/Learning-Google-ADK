
import asyncio
import uuid

from contextlib import aclosing
from pathlib import Path

from google.adk import Runner

from google.adk.sessions import (
    InMemorySessionService
)

from google.adk.artifacts import (
    InMemoryArtifactService
)

from google.adk.agents.run_config import RunConfig

from google.genai import types

from hr_workflow.agent import root_agent


APP_NAME = "hr_workflow_app"

USER_ID = "user_1"


async def main():

    session_id = str(uuid.uuid4())

    session_service = InMemorySessionService()

    artifact_service = InMemoryArtifactService()

    await session_service.create_session(
        app_name=APP_NAME,

        user_id=USER_ID,

        session_id=session_id
    )

    runner = Runner(
        agent=root_agent,

        app_name=APP_NAME,

        session_service=session_service,

        artifact_service=artifact_service
    )

    try:

        department = input(
            "Enter department name: "
        ).strip()

        if not department:

            raise ValueError(
                "Department name is required."
            )

        message = types.Content(
            role="user",

            parts=[
                types.Part(text=department)
            ]
        )

        events = runner.run_async(
            user_id=USER_ID,

            session_id=session_id,

            new_message=message,

            run_config=RunConfig(
                max_llm_calls=5
            )
        )

        async with aclosing(events):

            async for event in events:

                print(
                    "Node/author:",
                    event.author
                )

                output = getattr(
                    event,
                    "output",
                    None
                )

                if output is not None:

                    print("Output:", output)

                elif event.is_final_response():

                    for part in getattr(
                        event.content,
                        "parts",
                        []
                    ) or []:

                        if part.text and not getattr(
                            part,
                            "thought",
                            False
                        ):

                            print(part.text)

        session = await session_service.get_session(
            app_name=APP_NAME,

            user_id=USER_ID,

            session_id=session_id
        )

        metadata = session.state.get("last_report")

        if metadata:

            artifact = await artifact_service.load_artifact(
                app_name=APP_NAME,

                user_id=USER_ID,

                session_id=session_id,

                filename=metadata["filename"],

                version=metadata["version"]
            )

            if artifact and artifact.inline_data:

                output_dir = Path("generated_reports")

                output_dir.mkdir(exist_ok=True)

                output_file = (
                    output_dir
                    / metadata["filename"]
                )

                output_file.write_bytes(
                    artifact.inline_data.data
                )

                print(
                    "\nCSV exported:",
                    output_file
                )

    finally:

        await runner.close()


if __name__ == "__main__":

    asyncio.run(main())
