
from google.adk import Workflow
from google.adk.workflow import START


def normalize_department(
    node_input: str
) -> str:

    return node_input.strip().title()


def generate_message(
    node_input: str
) -> str:

    return (
        f"Generating an HR report for "
        f"{node_input}."
    )


root_agent = Workflow(
    name="department_workflow",

    edges=[
        (
            START,
            normalize_department,
            generate_message
        )
    ]
)
