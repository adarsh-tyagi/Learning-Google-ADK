
from google.adk.agents import Agent

from google.adk.tools.mcp_tool import (
    McpToolset,
    StreamableHTTPConnectionParams,
)

from hr_assistant.config import MODEL


calculator_toolset = McpToolset(

    connection_params=(
        StreamableHTTPConnectionParams(

            url="http://127.0.0.1:8001/mcp",
        )
    ),

    tool_filter=[
        "add",
        "multiply",
        "divide",
    ],
)


root_agent = Agent(

    name="http_calculator_agent",

    model=MODEL,

    instruction="""
    Use the external calculator MCP tools
    to perform arithmetic.

    Never invent results.
    """,

    tools=[
        calculator_toolset
    ],
)
