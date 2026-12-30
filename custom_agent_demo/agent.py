
from typing import AsyncGenerator

from google.adk.agents import (
    Agent,
    BaseAgent
)

from google.adk.agents.invocation_context import (
    InvocationContext
)

from google.adk.events import Event, EventActions
from google.genai import types

from hr_assistant.config import MODEL

from hr_assistant.repository import employee_repository


class EmployeeWorkflow(BaseAgent):

    report_agent: Agent

    async def _run_async_impl(
        self,
        ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:

        employee_id = "101"

        employee = await employee_repository.get_by_id(
            employee_id
        )

        if employee is None:

            yield Event(
                author=self.name,

                invocation_id=ctx.invocation_id,

                content=types.Content(
                    role="model",

                    parts=[
                        types.Part(
                            text="Employee not found."
                        )
                    ]
                )
            )

            return

        yield Event(
            author=self.name,

            invocation_id=ctx.invocation_id,

            actions=EventActions(
                state_delta={
                    "employee_data": employee
                }
            )
        )

        async for event in self.report_agent.run_async(
            ctx
        ):

            yield event


report_agent = Agent(
    name="employee_report_writer",

    model=MODEL,

    instruction="""
    Generate a short employee summary using:

    {employee_data}

    Do not invent information.
    """
)


root_agent = EmployeeWorkflow(
    name="custom_employee_workflow",

    report_agent=report_agent,

    sub_agents=[
        report_agent
    ]
)
