from google.adk.agents import Agent

from hr_assistant.config import MODEL

from hr_assistant.security import PRINCIPALS

from hr_assistant.secure_leave_tools import (
    create_leave_tools
)


# Simulated authenticated identity.
principal = PRINCIPALS["user_101"]


root_agent = Agent(
    name="secure_leave_agent",

    model=MODEL,

    instruction="""
    Help the authenticated employee manage leave.

    Use get_secure_leave_balance for balances.

    Use submit_secure_leave for leave requests.

    Explain that submission creates a pending
    request requiring separate HR approval.

    Never claim that leave is approved merely
    because the employee confirmed submission.

    Do not attempt to approve requests yourself.
    """,

    tools=create_leave_tools(principal)
)