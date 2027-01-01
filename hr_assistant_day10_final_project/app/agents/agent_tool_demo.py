"""Optional AgentTool adapter example for ADK 2.17.0.

For the main supervisor, sub_agents=[...] with mode="single_turn" is the
preferred inline delegation pattern. Use AgentTool when you deliberately want
to expose an agent as a tool-like call instead. Do not attach the same child
both as a sub-agent and as an AgentTool in the same supervisor.
"""

from typing import Any

from google.adk.tools.agent_tool import AgentTool


def wrap_agent_as_tool(agent: Any) -> AgentTool:
    return AgentTool(agent=agent)
