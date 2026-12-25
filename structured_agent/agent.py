import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google.adk.agents import Agent

load_dotenv(
    Path(__file__).resolve().parent.parent
    / "hr_assistant"
    / ".env"
)

class HRQuestionClassification(BaseModel):
    category: str = Field(
        description="Category of the HR question"
    )

    employee_id: str | None = Field(
        default=None,
        description="Employee ID, if provided"
    )

    requires_employee_data: bool
    

root_agent = Agent(
    name="hr_classifier",
    model=os.environ["GEMINI_MODEL"],
    instruction="""
    Classify HR questions.

    Categories:
    - employee_details
    - leave_balance
    - company_policy
    - other

    Extract employee ID when provided.
    Never invent an employee ID.
    """,
    output_schema=HRQuestionClassification,
    output_key="classification"
)