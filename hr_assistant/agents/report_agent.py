from google.adk.agents import Agent

from ..config import MODEL

from ..report_tools import (
    generate_department_report
)


def create_report_agent():

    return Agent(
        name="report_agent",

        model=MODEL,

        description=(
            "Generates department employee CSV reports "
            "and stores them as artifacts."
        ),

        instruction="""
        You are an HR report generation specialist.

        Use generate_department_report
        to generate requested CSV reports.

        Do not fabricate report contents.

        Return the report filename, version
        and employee count after successful generation.

        If report generation fails,
        report the failure accurately.
        """,

        tools=[
            generate_department_report
        ]
    )