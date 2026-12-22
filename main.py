import asyncio

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


from hr_assistant.agent import root_agent


APP_NAME = "hr_assistant"
USER_ID = "user_1"
SESSION_ID = "session_1"

async def main():
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID
    )
    
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    
    while True:
        print(f"NOTE: Enter exit to end the session.")
        user_query = input("Enter you query: ")
        if user_query.lower() == "exit":
            break
        
    
        message = types.Content(
            role="user",
            parts=[
                types.Part(text=user_query)
            ]
        )
    
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=message
        ):
            # print(f"Event: {event}")
            print(f"Event Author: {event.author}")
            if event.is_final_response():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            print(f"Agent: {part.text}")
                        

if __name__ == "__main__":
    asyncio.run(main())