
import sys

from pathlib import Path

from mcp import StdioServerParameters

from google.adk.agents import Agent

from google.adk.tools.mcp_tool import (
    McpToolset,
    StdioConnectionParams,
)

from hr_assistant.config import MODEL


PROJECT_ROOT = (
    Path(__file__).resolve().parents[1]
)

SERVER_PATH = (
    PROJECT_ROOT
    / "mcp_servers"
    / "calculator_server.py"
)


calculator_toolset = McpToolset(

    connection_params=StdioConnectionParams(

        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(SERVER_PATH)],
            cwd=str(PROJECT_ROOT),
        ),

        timeout=30,
    ),

    tool_filter=[
        "add",
        "subtract",
        "multiply",
        "divide",
    ],
)


root_agent = Agent(

    name="mcp_calculator_agent",

    model=MODEL,

    description="Calculator using MCP 2.x tools.",

    instruction="""
    You are a calculator assistant.

    Always use the appropriate calculator
    MCP tool for arithmetic operations.

    Never invent tool results.

    If a tool returns an error,
    explain the error clearly.
    """,

    tools=[
        calculator_toolset
    ],
)
