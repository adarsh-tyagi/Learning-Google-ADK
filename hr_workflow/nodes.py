
import csv
import io

from google.adk import Context, Event

from google.genai import types

from hr_assistant.repository import (
    employee_repository
)

from .schemas import (
    DepartmentReport,
    EmployeeRecord,
    NarrativeSummary
)


async def fetch_department(
    node_input: str
):

    department = node_input.strip()

    employees = await employee_repository.get_by_department(
        department
    )

    if not employees:

        return Event(
            route="not_found",

            output={
                "department": department
            }
        )

    return Event(
        route="found",

        output={
            "department": employees[0]["department"],
            "employees": employees
        }
    )


def calculate_statistics(
    node_input: dict
) -> DepartmentReport:

    employees = [
        EmployeeRecord.model_validate(employee)

        for employee in node_input["employees"]
    ]

    total_employees = len(employees)

    total_leaves = sum(
        employee.leave_balance
        for employee in employees
    )

    average = (
        total_leaves / total_employees
        if total_employees
        else 0.0
    )

    return DepartmentReport(
        department=node_input["department"],

        employees=employees,

        total_employees=total_employees,

        total_remaining_leaves=total_leaves,

        average_remaining_leaves=round(average, 2)
    )


def validate_report(
    ctx: Context,
    node_input: DepartmentReport
) -> DepartmentReport:

    expected_total = sum(
        employee.leave_balance
        for employee in node_input.employees
    )

    expected_count = len(
        node_input.employees
    )

    expected_average = round(
        expected_total / expected_count
        if expected_count
        else 0.0,
        2
    )

    if node_input.total_employees != expected_count:

        raise ValueError(
            "Employee count validation failed."
        )

    if node_input.total_remaining_leaves != expected_total:

        raise ValueError(
            "Leave balance validation failed."
        )

    if node_input.average_remaining_leaves != expected_average:

        raise ValueError(
            "Average leave validation failed."
        )

    if any(
        employee.department.casefold()
        != node_input.department.casefold()
        for employee in node_input.employees
    ):

        raise ValueError(
            "Department validation failed."
        )

    ctx.state["temp:validated_report"] = (
        node_input.model_dump(mode="json")
    )

    return node_input


async def save_report(
    ctx: Context,
    node_input: NarrativeSummary
) -> str:

    report = DepartmentReport.model_validate(
        ctx.state["temp:validated_report"]
    )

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

    writer.writerows(
        employee.model_dump()
        for employee in report.employees
    )

    artifact = types.Part.from_bytes(
        data=buffer.getvalue().encode("utf-8"),

        mime_type="text/csv"
    )

    filename = "department_workflow_report.csv"

    version = await ctx.save_artifact(
        filename=filename,

        artifact=artifact
    )

    ctx.state["last_report"] = {
        "filename": filename,

        "version": version,

        "department": report.department
    }

    return (
        f"Department: {report.department}\n"
        f"Employees: {report.total_employees}\n"
        f"Total remaining leaves: "
        f"{report.total_remaining_leaves}\n"
        f"Average remaining leaves: "
        f"{report.average_remaining_leaves}\n\n"
        f"Summary:\n{node_input.summary}\n\n"
        f"Report artifact: {filename}\n"
        f"Artifact version: {version}"
    )


def department_not_found(
    node_input: dict
) -> str:

    return (
        "No employee records were found for "
        f"{node_input['department']}."
    )
