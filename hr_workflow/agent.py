
from google.adk import Agent, Workflow

from google.adk.workflow import START

from hr_assistant.config import MODEL

from .schemas import (
    DepartmentReport,
    NarrativeSummary
)

from .nodes import (
    fetch_department,
    calculate_statistics,
    validate_report,
    save_report,
    department_not_found
)


summary_agent = Agent(
    name="department_summary",

    model=MODEL,

    mode="single_turn",

    description=(
        "Generates a concise narrative "
        "from validated HR report data."
    ),

    instruction="""
    Generate a short, qualitative summary
    of the supplied department report.

    Use only the provided data.

    Do not invent employee information,
    company policies or conclusions.

    Do not recalculate the numerical statistics.

    The authoritative statistics will be
    rendered separately by application code.
    """,

    input_schema=DepartmentReport,

    output_schema=NarrativeSummary
)


root_agent = Workflow(
    name="department_report_workflow",

    edges=[
        (
            START,

            fetch_department,

            {
                "found": calculate_statistics,

                "not_found": department_not_found
            }
        ),

        (
            calculate_statistics,

            validate_report,

            summary_agent,

            save_report
        )
    ]
)
