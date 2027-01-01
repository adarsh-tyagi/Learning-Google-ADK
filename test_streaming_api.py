import asyncio
import os

import httpx

from dotenv import load_dotenv


load_dotenv("hr_assistant/.env")


async def main():

    token = os.environ["HR_USER_101_TOKEN"]

    headers = {

        "Authorization": f"Bearer {token}"
    }

    async with httpx.AsyncClient(

        base_url="http://127.0.0.1:8000",

        headers=headers,

        timeout=120,
    ) as client:

        session_response = await client.post(
            "/sessions"
        )

        session_response.raise_for_status()

        session_id = (
            session_response.json()["session_id"]
        )

        async with client.stream(

            "POST",

            "/chat/stream",

            json={

                "session_id": session_id,

                "message": (
                    "Explain our annual leave policy."
                ),
            },

        ) as response:

            response.raise_for_status()

            async for line in response.aiter_lines():

                print(line)


if __name__ == "__main__":
    asyncio.run(main())