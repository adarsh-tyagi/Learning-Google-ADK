
from google.adk import Workflow

from google.adk.workflow import (
    START
)
from google.adk.events import RequestInput


def prepare_request(
    node_input: str
) -> str:

    return node_input.strip()


async def ask_for_approval(
    node_input: str
):

    yield RequestInput(
        message=(
            f"Request: {node_input}\n"
            "Do you approve? Enter yes or no."
        )
    )


def process_decision(
    node_input: str
) -> str:

    decision = node_input.strip().casefold()

    if decision == "yes":

        return "Demo request approved."

    if decision == "no":

        return "Demo request rejected."

    return "Invalid approval response."


root_agent = Workflow(

    name="human_approval_workflow",

    edges=[
        (
            START,

            prepare_request,

            ask_for_approval,

            process_decision
        )
    ]
)
