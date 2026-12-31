from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from hr_assistant.config import MODEL


def submit_demo_leave(days: int) -> dict:
    """Submit a fictional leave request."""

    if type(days) is not int or not 1 <= days <= 30:

        return {"status": "invalid_request"}

    return {
        "status": "submitted",
        "days": days
    }


root_agent = Agent(
    name="confirmation_demo",

    model=MODEL,

    instruction="""
    Help users submit fictional leave requests.

    Use submit_demo_leave.

    Never claim submission succeeded before
    the tool reports success.
    """,

    tools=[
        FunctionTool(
            func=submit_demo_leave,

            require_confirmation=True
        )
    ]
)