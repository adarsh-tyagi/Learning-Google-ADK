
from google.adk.agents import (
    Agent,
    LoopAgent,
    SequentialAgent
)

from google.adk.tools import ToolContext

from hr_assistant.config import MODEL


def exit_loop(
    tool_context: ToolContext
) -> dict:
    """Mark the draft as approved and exit the loop."""

    tool_context.state["review_approved"] = True

    tool_context.actions.escalate = True

    return {"status": "approved"}


initial_writer = Agent(
    name="initial_writer",
    model=MODEL,

    instruction="""
    Write a short explanation of annual leave
    for a fictional company.

    The company offers exactly 20 annual leave days.

    Keep the explanation under 100 words.
    """,

    output_key="draft_report"
)


reviewer = Agent(
    name="reviewer",
    model=MODEL,

    instruction="""
    Review the current draft:

    {draft_report}

    Requirements:
    - Must state 20 annual leave days.
    - Must be concise.
    - Must not invent additional company policies.

    If all requirements are satisfied,
    call exit_loop.

    Otherwise, return specific improvement feedback.
    """,

    tools=[exit_loop],

    output_key="review_feedback"
)


refiner = Agent(
    name="refiner",
    model=MODEL,

    instruction="""
    Improve this draft:

    {draft_report}

    Based on the feedback:

    {review_feedback?}

    Return only the revised draft.
    """,

    output_key="draft_report"
)


review_loop = LoopAgent(
    name="review_loop",

    max_iterations=3,

    sub_agents=[
        reviewer,
        refiner
    ]
)


finalizer = Agent(
    name="finalizer",
    model=MODEL,

    instruction="""
    Final draft:
    {draft_report}

    Review approval status:
    {review_approved?}

    Return the final draft.

    Do not claim the draft was approved
    unless the approval status is true.
    """,

    output_key="final_report"
)


root_agent = SequentialAgent(
    name="report_review_pipeline",

    sub_agents=[
        initial_writer,
        review_loop,
        finalizer
    ]
)
