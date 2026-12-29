
import os
from pathlib import Path

from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool


load_dotenv(
    Path(__file__).resolve().parent.parent
    / "hr_assistant"
    / ".env"
)

MODEL = os.environ["GEMINI_MODEL"]


def get_employee_details(employee_id: str) -> dict:
    """Retrieve fictional employee details."""

    employees = {
        "101": {
            "name": "Rahul",
            "department": "Engineering"
        },
        "102": {
            "name": "Amit",
            "department": "Finance"
        }
    }

    employee = employees.get(employee_id)

    if not employee:
        return {"error": "Employee not found"}

    return {
        "employee_id": employee_id,
        **employee
    }


def get_leave_balance(employee_id: str) -> dict:
    """Retrieve fictional employee leave balance."""

    balances = {
        "101": 12,
        "102": 8
    }

    if employee_id not in balances:
        return {"error": "Employee not found"}

    return {
        "employee_id": employee_id,
        "leave_balance": balances[employee_id]
    }


employee_agent = Agent(
    name="employee_agent",
    model=MODEL,

    description="Retrieve employee profiles and departments.",

    instruction="""
    Use get_employee_details to retrieve
    the requested employee information.

    Return only relevant factual information.
    """,

    tools=[get_employee_details]
)


leave_agent = Agent(
    name="leave_agent",
    model=MODEL,

    description="Retrieve individual employee leave balances.",

    instruction="""
    Use get_leave_balance to retrieve
    the requested employee's remaining leave.

    Return the result accurately.
    """,

    tools=[get_leave_balance]
)


root_agent = Agent(
    name="hr_supervisor",
    model=MODEL,

    instruction="""
    You are an HR supervisor.

    Use employee_agent to retrieve employee
    profile information.

    Use leave_agent to retrieve leave balances.

    When a request requires both capabilities,
    invoke both specialists and combine
    their results into one response.

    Never invent employee information.
    """,

    tools=[
        AgentTool(agent=employee_agent),
        AgentTool(agent=leave_agent)
    ]
)
