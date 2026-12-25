
import logging
import sqlite3

from google.adk.tools import ToolContext

from .repository import employee_repository

logger = logging.getLogger(__name__)


async def get_employee_details(employee_id: str) -> dict:
    """
    Retrieve employee details using employee ID.

    Args:
        employee_id: Unique employee identifier.
    """

    try:

        employee = await employee_repository.get_by_id(
            employee_id
        )

        if employee is None:
            return {
                "status": "error",
                "error_code": "EMPLOYEE_NOT_FOUND",
                "message": "Employee not found."
            }

        return {
            "status": "success",
            "employee": employee
        }

    except sqlite3.Error:

        logger.exception("Employee lookup failed")

        return {
            "status": "error",
            "error_code": "DATABASE_ERROR",
            "message": "Unable to retrieve employee details."
        }


async def get_leave_balance(employee_id: str) -> dict:
    """
    Retrieve remaining leave balance of an employee.

    Args:
        employee_id: Unique employee identifier.
    """

    result = await get_employee_details(employee_id)

    if result["status"] == "error":
        return result

    employee = result["employee"]

    return {
        "status": "success",
        "employee_id": employee_id,
        "remaining_leave_days": employee["leave_balance"]
    }


async def get_department_employees(
    department: str
) -> dict:
    """
    Retrieve employees belonging to a department.

    Args:
        department: Department name.
    """

    try:

        employees = await employee_repository.get_by_department(
            department
        )

        return {
            "status": "success",
            "department": department,
            "total_employees": len(employees),
            "employees": employees
        }

    except sqlite3.Error:

        logger.exception("Department lookup failed")

        return {
            "status": "error",
            "error_code": "DATABASE_ERROR",
            "message": "Unable to retrieve department employees."
        }


async def remember_employee(
    employee_id: str,
    tool_context: ToolContext
) -> dict:
    """Remember an existing employee ID in session state."""

    result = await get_employee_details(employee_id)

    if result["status"] == "error":
        return result

    tool_context.state["employee_id"] = employee_id

    return {
        "status": "success",
        "employee_id": employee_id
    }


async def get_my_leave_balance(
    tool_context: ToolContext
) -> dict:
    """Retrieve leave balance for the remembered employee."""

    employee_id = tool_context.state.get("employee_id")

    if not employee_id:
        return {
            "status": "error",
            "error_code": "MISSING_EMPLOYEE_ID",
            "message": "Please provide your employee ID."
        }

    return await get_leave_balance(employee_id)


async def get_department_leave_summary(department: str) -> dict:
    """Returns the department's average leaves balance"""
    try:
    
        leave_summary = await employee_repository.department_leave_summary(
            department
        )
        print("leave summary")
        print(leave_summary)
        total_employee = leave_summary["total_employee"]
        total_remaining_leaves = leave_summary["total_remaining_leaves"]
        average_remaining_leaves = leave_summary["average_remaining_leaves"]

        return {
            "status": "success",
            "department": department,
            "total_employees": total_employee,
            "total_remaining_leaves": total_remaining_leaves,
            "average_remaining_leaves": average_remaining_leaves
        }
    
    except sqlite3.Error:

        logger.exception("Department lookup failed")

        return {
            "status": "error",
            "error_code": "DATABASE_ERROR",
            "message": "Unable to retrieve department employees leave summary."
        }


def get_leave_policy() -> dict:
    """Retrieve the fictional company's leave policy."""

    return {
        "status": "success",
        "annual_leave": 20,
        "sick_leave": 10,
        "casual_leave": 5
    }
