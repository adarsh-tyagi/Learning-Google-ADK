
import csv
import io

from google.adk.tools import ToolContext
from google.genai import types

from .repository import employee_repository


async def generate_department_report(
    department: str,
    tool_context: ToolContext
) -> dict:
    """
    Generate a CSV report containing employee
    information for a department.
    """

    employees = (
        await employee_repository.get_by_department(
            department
        )
    )

    if not employees:

        return {
            "status": "error",
            "message": "No matching employees found."
        }

    buffer = io.StringIO()

    writer = csv.DictWriter(
        buffer,
        fieldnames=[
            "employee_id",
            "name",
            "department",
            "leave_balance"
        ]
    )

    writer.writeheader()

    writer.writerows(employees)

    report_bytes = buffer.getvalue().encode("utf-8")

    artifact = types.Part.from_bytes(
        data=report_bytes,
        mime_type="text/csv"
    )

    filename = "department_report.csv"

    version = await tool_context.save_artifact(
        filename=filename,
        artifact=artifact
    )

    tool_context.state["last_report"] = {
        "filename": filename,
        "version": version,
        "department": department
    }

    return {
        "status": "success",
        "filename": filename,
        "version": version,
        "employee_count": len(employees)
    }
