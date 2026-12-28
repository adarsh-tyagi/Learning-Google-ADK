
import asyncio

from google.adk.artifacts import InMemoryArtifactService

from google.genai import types


APP_NAME = "hr_app"
USER_ID = "user_1"
SESSION_ID = "session_1"


async def main():

    service = InMemoryArtifactService()

    report = (
        "employee_id,name,leave_balance\n"
        "101,Rahul,12\n"
        "103,Priya,15\n"
    )

    artifact = types.Part.from_bytes(
        data=report.encode("utf-8"),
        mime_type="text/csv"
    )

    version = await service.save_artifact(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        filename="employees.csv",
        artifact=artifact
    )

    print("Artifact version:", version)

    loaded = await service.load_artifact(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        filename="employees.csv"
    )

    if loaded and loaded.inline_data:

        print(
            loaded.inline_data.data.decode("utf-8")
        )

    filenames = await service.list_artifact_keys(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID
    )

    print("Available artifacts:", filenames)


if __name__ == "__main__":
    asyncio.run(main())
