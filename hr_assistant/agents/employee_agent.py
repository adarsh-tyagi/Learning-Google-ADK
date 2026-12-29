
from google.adk.agents import Agent

from ..config import MODEL

from ..tools import (
    get_employee_details,
    get_department_employees
)


def create_employee_agent():

    return Agent(
        name="employee_agent",

        model=MODEL,

        description=(
            "Retrieves employee profiles, "
            "departments and department employee lists."
        ),

        instruction="""
        You are an employee information specialist.

        Use the available tools to retrieve
        accurate employee information.

        Never invent employee records.

        If an employee does not exist,
        return that information clearly.

        Return only information relevant
        to the delegated request.
        """,

        tools=[
            get_employee_details,
            get_department_employees
        ]
    )
