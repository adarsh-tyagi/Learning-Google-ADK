
from google.adk.agents import (
    Agent,
    ParallelAgent,
    SequentialAgent
)

from hr_assistant.config import MODEL

from hr_assistant.tools import (
    get_employee_details,
    get_leave_balance,
    get_leave_policy
)


employee_agent = Agent(
    name="employee_research",
    model=MODEL,

    instruction="""
    Retrieve employee 101's profile
    using get_employee_details.
    """,

    tools=[get_employee_details],

    output_key="employee_result"
)


leave_agent = Agent(
    name="leave_research",
    model=MODEL,

    instruction="""
    Retrieve employee 101's remaining leave
    balance using get_leave_balance.
    """,

    tools=[get_leave_balance],

    output_key="leave_result"
)


policy_agent = Agent(
    name="policy_research",
    model=MODEL,

    instruction="""
    Retrieve company leave policy
    using get_leave_policy.
    """,

    tools=[get_leave_policy],

    output_key="policy_result"
)


parallel_research = ParallelAgent(
    name="parallel_research",

    sub_agents=[
        employee_agent,
        leave_agent,
        policy_agent
    ]
)


aggregator = Agent(
    name="hr_aggregator",
    model=MODEL,

    instruction="""
    Combine the following specialist results.

    Employee:
    {employee_result}

    Leave balance:
    {leave_result}

    Company policy:
    {policy_result}

    Generate one concise HR summary.

    Explain any unavailable information.
    Never fabricate missing facts.
    """,

    output_key="final_summary"
)


root_agent = SequentialAgent(
    name="hr_parallel_pipeline",

    sub_agents=[
        parallel_research,
        aggregator
    ]
)
