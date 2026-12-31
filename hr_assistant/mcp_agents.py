
from google.adk.agents import Agent

from .config import MODEL

from .mcp_factory import create_hr_toolset


def create_employee_agent(user_id: str):

    return Agent(

        name="employee_agent",

        model=MODEL,

        description=(
            "Retrieve authorized employee profiles."
        ),

        instruction="""
        Use get_employee_profile.

        Respect authorization denials.

        Never fabricate employee records.
        """,

        tools=[
            create_hr_toolset(
                user_id,
                ["get_employee_profile"],
            )
        ],
    )


def create_leave_agent(user_id: str):

    return Agent(

        name="leave_agent",

        model=MODEL,

        description=(
            "Retrieve the authenticated employee's "
            "current leave balance."
        ),

        instruction="""
        Use get_my_leave_balance.

        Return factual leave information only.

        Never claim to approve leave.
        """,

        tools=[
            create_hr_toolset(
                user_id,
                ["get_my_leave_balance"],
            )
        ],
    )


def create_policy_agent(user_id: str):

    return Agent(

        name="policy_agent",

        model=MODEL,

        description="Retrieve company HR policies.",

        instruction="""
        Use get_leave_policy.

        Explain only the available policy data.
        """,

        tools=[
            create_hr_toolset(
                user_id,
                ["get_leave_policy"],
            )
        ],
    )
