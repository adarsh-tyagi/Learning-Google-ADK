
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool


load_dotenv(
    Path(__file__).resolve().parent.parent
    / "hr_assistant"
    / ".env"
)

MODEL = os.environ["GEMINI_MODEL"]


class ClassificationInput(BaseModel):

    question: str = Field(
        description="The HR question to classify"
    )


class ClassificationOutput(BaseModel):

    category: Literal[
        "employee",
        "leave",
        "policy",
        "report",
        "other"
    ]


classifier = Agent(
    name="classify_hr_question",
    model=MODEL,

    description="Classify an HR question into its business category.",

    instruction="""
    Classify the provided question.

    employee: Employee profile information.
    leave: Individual leave balances.
    policy: General company policy.
    report: Report generation.
    other: Anything else.
    """,

    input_schema=ClassificationInput,

    output_schema=ClassificationOutput
)


root_agent = Agent(
    name="hr_coordinator",
    model=MODEL,

    instruction="""
    Use classify_hr_question to classify
    the user's request. 
    Return the classification category for provided user query.

    Report the returned category accurately.
    """,

    tools=[
        AgentTool(agent=classifier)
    ]
)
