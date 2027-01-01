
import os

import pytest

from google.adk.evaluation import AgentEvaluator


@pytest.mark.asyncio
@pytest.mark.skipif(
    os.getenv("RUN_LIVE_EVALS") != "1",
    reason="Live Gemini evaluation is disabled",
)
async def test_hr_policy_agent():

    await AgentEvaluator.evaluate(

        agent_module="hr_mcp_agent",

        eval_dataset_file_path_or_dir=(
            "evaluation/hr_policy.test.json"
        ),

        num_runs=1,
    )
