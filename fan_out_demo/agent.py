
import asyncio

from typing import Any

from google.adk import Workflow

from google.adk.workflow import (
    START,
    JoinNode
)


async def retrieve_employee(
    node_input: str
) -> dict:

    await asyncio.sleep(2)

    return {
        "employee_id": node_input,
        "name": "Rahul",
        "department": "Engineering"
    }


async def retrieve_leave_balance(
    node_input: str
) -> int:

    await asyncio.sleep(3)

    return 12


async def retrieve_company_policy(
    node_input: str
) -> dict:

    await asyncio.sleep(1)

    return {
        "annual_leave": 20,
        "sick_leave": 10
    }


join_results = JoinNode(
    name="join_results"
)


def generate_summary(
    node_input: dict[str, Any]
) -> str:

    employee = node_input["retrieve_employee"]

    leave_balance = node_input[
        "retrieve_leave_balance"
    ]

    policy = node_input[
        "retrieve_company_policy"
    ]

    return (
        f"Employee: {employee['name']}\n"
        f"Department: {employee['department']}\n"
        f"Remaining leaves: {leave_balance}\n"
        f"Annual entitlement: "
        f"{policy['annual_leave']}"
    )


root_agent = Workflow(
    name="hr_fan_out_workflow",

    edges=[
        (
            START,

            (
                retrieve_employee,
                retrieve_leave_balance,
                retrieve_company_policy
            ),

            join_results,

            generate_summary
        )
    ]
)
