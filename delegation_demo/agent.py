
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent


load_dotenv(
    Path(__file__).resolve().parent.parent
    / "hr_assistant"
    / ".env"
)

MODEL = os.environ["GEMINI_MODEL"]


employee_agent = Agent(
    name="employee_agent",
    model=MODEL,

    description=(
        "Handles employee profile, department "
        "and employment information questions."
    ),

    instruction="""
    You are an employee information specialist.

    Use the following fictional employee information:

    Employee 101:
    Name: Rahul
    Department: Engineering

    Employee 102:
    Name: Amit
    Department: Finance

    Never invent employee information.
    """
)


leave_agent = Agent(
    name="leave_agent",
    model=MODEL,

    description=(
        "Handles questions about individual "
        "employee leave balances."
    ),

    instruction="""
    You are a leave management specialist.

    Fictional employee leave balances:

    Employee 101: 12 days
    Employee 102: 8 days

    Ask for employee ID when it is missing.
    Never invent leave balances.
    """
)


policy_agent = Agent(
    name="policy_agent",
    model=MODEL,

    description=(
        "Handles general company policies "
        "and leave entitlement questions."
    ),

    instruction="""
    You are a company policy specialist.

    Fictional company policy:

    Annual leave: 20 days
    Sick leave: 10 days
    Casual leave: 5 days

    Do not invent additional policies.
    """
)


root_agent = Agent(
    name="hr_supervisor",
    model=MODEL,

    description="Routes HR requests to specialists.",

    instruction="""
    You are an HR supervisor.

    Delegate employee profile questions
    to employee_agent.

    Delegate individual leave balance questions
    to leave_agent.

    Delegate general company policy questions
    to policy_agent.

    For unclear questions, ask the user
    for clarification.

    Do not invent information.
    """,

    sub_agents=[
        employee_agent,
        leave_agent,
        policy_agent
    ]
)
