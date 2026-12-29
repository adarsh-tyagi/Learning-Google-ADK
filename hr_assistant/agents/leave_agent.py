
from google.adk.agents import Agent

from ..config import MODEL

from ..tools import (
    get_leave_balance,
    get_my_leave_balance
)


def create_leave_agent():

    return Agent(
        name="leave_agent",

        model=MODEL,

        description=(
            "Retrieves individual employee leave balances "
            "using an employee ID or remembered identity."
        ),

        instruction="""
        You are a leave management specialist.

        Use get_leave_balance when an employee ID
        is explicitly provided.

        Use get_my_leave_balance when the request
        refers to the current remembered employee.

        Never invent leave balances.

        If the employee ID is unavailable,
        report that information to the caller.
        """,

        tools=[
            get_leave_balance,
            get_my_leave_balance
        ]
    )
