
from google.adk.agents import Agent, SequentialAgent

from hr_assistant.config import MODEL
from hr_assistant.tools import get_department_employees


data_agent = Agent(
    name="data_agent",
    model=MODEL,

    instruction="""
    Retrieve the requested department's
    employee records using the available tool.

    Return factual employee information.
    Never invent records.
    """,

    tools=[get_department_employees],

    output_key="employee_data"
)


report_agent = Agent(
    name="report_writer",
    model=MODEL,

    instruction="""
    Generate a short HR report from
    the following employee data:

    {employee_data}

    Include employee names, department
    and leave balances where available.

    Do not invent missing information.
    """,

    output_key="draft_report"
)


reviewer_agent = Agent(
    name="report_reviewer",
    model=MODEL,

    instruction="""
    Original employee information:

    {employee_data}

    Draft report:

    {draft_report}

    Verify the report against the source data.

    Correct any unsupported statements.

    Return the corrected final report.
    """,

    output_key="final_report"
)


root_agent = SequentialAgent(
    name="hr_report_pipeline",

    sub_agents=[
        data_agent,
        report_agent,
        reviewer_agent
    ]
)
