from __future__ import annotations

import asyncio

from google.adk.evaluation.agent_evaluator import AgentEvaluator
from google.adk.evaluation.eval_case import EvalCase, Invocation, SessionInput
from google.adk.evaluation.eval_config import EvalConfig
from google.adk.evaluation.eval_set import EvalSet
from google.genai import types

from app import database


def content(text: str, role: str) -> types.Content:
    return types.Content(
        role=role,
        parts=[types.Part.from_text(text=text)],
    )


async def main() -> None:
    database.init_db()

    eval_set = EvalSet(
        eval_set_id="hr_policy_smoke",
        name="HR policy smoke tests",
        description="Checks that the agent grounds annual leave answers in the policy tool.",
        eval_cases=[
            EvalCase(
                eval_id="annual_leave_entitlement",
                session_input=SessionInput(
                    app_name="hr_assistant",
                    user_id="evaluation_user",
                ),
                conversation=[
                    Invocation(
                        user_content=content(
                            "How many annual leave days do employees receive?",
                            "user",
                        ),
                        final_response=content(
                            "Employees receive 20 annual leave days.",
                            "model",
                        ),
                    )
                ],
            )
        ],
    )

    # response_match_score is a lexical regression metric, not an LLM judge.
    # Keep the threshold modest because the model may explain the policy in
    # different words. Tool behavior is also covered by deterministic pytest.
    config = EvalConfig(criteria={"response_match_score": 0.2})

    await AgentEvaluator.evaluate_eval_set(
        agent_module="app.agents.agent",
        eval_set=eval_set,
        eval_config=config,
        num_runs=1,
        parallelism=1,
    )


if __name__ == "__main__":
    asyncio.run(main())
