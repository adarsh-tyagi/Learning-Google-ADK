
import asyncio
import logging
import os
import re
import sys

from mcp.server.mcpserver import MCPServer

from hr_assistant.repository import (
    employee_repository,
)

from hr_assistant.security import (
    PRINCIPALS,
    can_read_employee,
)

from hr_assistant.leave_service import (
    leave_service,
)


logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
)

logger = logging.getLogger(__name__)


mcp = MCPServer(

    name="Secure HR MCP Server",

    version="1.0.0",

    instructions=(
        "Provides authorized employee profiles, "
        "leave balances and fictional HR policies."
    ),
)


def get_principal():
    """
    Resolve the process-bound local demo identity.

    Not a production authentication mechanism.
    """

    user_id = os.environ.get(
        "HR_DEMO_USER_ID"
    )

    principal = PRINCIPALS.get(user_id)

    if principal is None:

        raise PermissionError(
            "Invalid or missing demo identity."
        )

    return principal


@mcp.tool(structured_output=True)
async def get_employee_profile(
    employee_id: str,
) -> dict:
    """Retrieve an authorized employee profile."""

    principal = get_principal()

    if not re.fullmatch(
        r"[0-9]{1,10}",
        employee_id,
    ):

        return {
            "status": "error",
            "code": "INVALID_EMPLOYEE_ID",
        }

    if not can_read_employee(
        principal,
        employee_id,
    ):

        logger.warning(
            "Employee access denied"
        )

        return {
            "status": "error",
            "code": "ACCESS_DENIED",
        }

    employee = await employee_repository.get_by_id(
        employee_id
    )

    if employee is None:

        return {
            "status": "error",
            "code": "EMPLOYEE_NOT_FOUND",
        }

    return {
        "status": "success",
        "employee_id": employee["employee_id"],
        "name": employee["name"],
        "department": employee["department"],
    }


@mcp.tool(structured_output=True)
async def get_my_leave_balance() -> dict:
    """Retrieve the current employee's leave balance."""

    principal = get_principal()

    try:

        balance = await asyncio.to_thread(
            leave_service.get_balance,
            principal,
        )

    except ValueError:

        return {
            "status": "error",
            "code": "EMPLOYEE_NOT_FOUND",
        }

    return {
        "status": "success",
        "employee_id": principal.employee_id,
        "remaining_leave_days": balance,
    }


@mcp.tool(structured_output=True)
def get_leave_policy() -> dict:
    """Retrieve the fictional company leave policy."""

    get_principal()

    return {
        "status": "success",
        "annual_leave_days": 20,
        "sick_leave_days": 10,
        "casual_leave_days": 5,
    }


@mcp.tool(structured_output=True)
async def get_department_profiles(
    department: str,
) -> dict:
    """Retrieve department profiles for HR administrators."""

    principal = get_principal()

    if principal.role != "hr_admin":

        return {
            "status": "error",
            "code": "ACCESS_DENIED",
        }

    department = department.strip()

    if not department or len(department) > 100:

        return {
            "status": "error",
            "code": "INVALID_DEPARTMENT",
        }

    employees = (
        await employee_repository.get_by_department(
            department
        )
    )

    profiles = [

        {
            "employee_id": item["employee_id"],
            "name": item["name"],
            "department": item["department"],
        }

        for item in employees
    ]

    return {
        "status": "success",
        "employees": profiles,
        "returned_count": len(profiles),
    }


@mcp.resource("hr://policies/annual-leave")
def annual_leave_resource() -> str:

    get_principal()

    return (
        "The fictional company provides "
        "20 annual leave days."
    )


@mcp.prompt()
def employee_summary_prompt(
    employee_id: str,
) -> str:

    get_principal()

    return (
        f"Prepare a summary of employee "
        f"{employee_id} using authorized data only."
    )


if __name__ == "__main__":

    # Intentionally stdio-only because this
    # demo uses a process-bound identity.

    mcp.run(transport="stdio")
