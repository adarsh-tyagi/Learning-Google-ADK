from pathlib import Path

from google.adk.evaluation.eval_set import EvalSet


path = Path("evaluation/hr_policy.test.json")

eval_set = EvalSet.model_validate_json(
    path.read_text(encoding="utf-8")
)

print("Eval set:", eval_set.eval_set_id)

for case in eval_set.eval_cases:

    print("Case:", case.eval_id)

    for invocation in case.conversation:

        print("User:", invocation.user_content)
        print("Expected:", invocation.final_response)

print("Dataset validation successful.")