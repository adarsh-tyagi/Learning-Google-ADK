from google.adk.agents import Agent

from ..config import MODEL

from ..tools import get_leave_policy


def create_policy_agent():

    return Agent(
        name="policy_agent",

        model=MODEL,

        description=(
            "Answers general company policy questions "
            "and leave entitlement questions."
        ),

        instruction="""
        You are a company policy specialist.

        Retrieve company leave policies
        using get_leave_policy.

        Explain the available policy accurately.

        Do not invent additional company policies.

        Do not confuse general leave entitlement
        with an employee's remaining balance.
        """,

        tools=[
            get_leave_policy
        ]
    )