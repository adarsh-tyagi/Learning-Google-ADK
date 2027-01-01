
import pytest

from google.adk.agents import Agent
from google.adk.agents.callback_context import (
    CallbackContext,
)
from google.adk.models import (
    LlmRequest,
    LlmResponse,
)
from google.adk.runners import InMemoryRunner

from google.genai import types

from hr_assistant.config import MODEL


@pytest.mark.asyncio
async def test_agent_tool_execution():

    calls = []
    model_steps = 0

    def get_leave_policy() -> dict:
        """Return the fictional company's leave policy."""

        calls.append("get_leave_policy")

        return {
            "annual_leave_days": 20,
        }

    def scripted_model(
        callback_context: CallbackContext,
        llm_request: LlmRequest,
    ) -> LlmResponse:

        nonlocal model_steps

        model_steps += 1

        if model_steps == 1:

            return LlmResponse(

                content=types.Content(

                    role="model",

                    parts=[
                        types.Part(
                            function_call=types.FunctionCall(
                                name="get_leave_policy",
                                args={},
                            )
                        )
                    ],
                )
            )

        if model_steps == 2:

            return LlmResponse(

                content=types.Content(

                    role="model",

                    parts=[
                        types.Part(
                            text="Employees receive 20 annual leave days."
                        )
                    ],
                )
            )

        raise AssertionError(
            "Unexpected additional model request"
        )

    agent = Agent(

        name="scripted_hr_agent",

        model=MODEL,

        tools=[get_leave_policy],

        before_model_callback=scripted_model,
    )

    runner = InMemoryRunner(agent=agent)

    try:

        session = await runner.session_service.create_session(

            app_name=runner.app_name,

            user_id="test_user",
        )

        message = types.Content(

            role="user",

            parts=[
                types.Part(
                    text="What is the annual leave policy?"
                )
            ],
        )

        texts = []

        async for event in runner.run_async(

            user_id="test_user",

            session_id=session.id,

            new_message=message,
        ):

            if event.is_final_response():

                for part in (
                    event.content.parts
                    if event.content
                    else []
                ):

                    if part.text:
                        texts.append(part.text)

        assert calls == ["get_leave_policy"]

        assert model_steps == 2

        assert "20 annual leave days" in " ".join(
            texts
        )

    finally:

        await runner.close()
