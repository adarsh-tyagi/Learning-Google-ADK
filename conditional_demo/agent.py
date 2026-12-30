
from google.adk import Event, Workflow

from google.adk.workflow import (
    START,
    DEFAULT_ROUTE
)

from hr_assistant.repository import employee_repository


async def validate_employee(
    node_input: str
):

    employee_id = node_input.strip()

    employee = await employee_repository.get_by_id(
        employee_id
    )

    if employee is None:

        return Event(
            route="not_found",

            output={
                "employee_id": employee_id
            }
        )

    return Event(
        route="found",

        output=employee
    )


def generate_employee_summary(
    node_input: dict
) -> str:

    return (
        f"Employee {node_input['employee_id']}: "
        f"{node_input['name']} belongs to "
        f"{node_input['department']} and has "
        f"{node_input['leave_balance']} remaining leaves."
    )


def employee_not_found(
    node_input: dict
) -> str:

    return (
        f"Employee {node_input['employee_id']} "
        f"was not found."
    )


def unexpected_route() -> str:

    return "Unable to process the employee request."


root_agent = Workflow(
    name="conditional_employee_workflow",

    edges=[
        (
            START,
            validate_employee,

            {
                "found": generate_employee_summary,

                "not_found": employee_not_found,

                DEFAULT_ROUTE: unexpected_route
            }
        )
    ]
)
