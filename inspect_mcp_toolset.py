
import asyncio
import sys

from pathlib import Path

from mcp import StdioServerParameters

from google.adk.tools.mcp_tool import (
    McpToolset,
    StdioConnectionParams,
)


SERVER_PATH = (
    Path(__file__).resolve().parent
    / "mcp_servers"
    / "calculator_server.py"
)


async def main():

    toolset = McpToolset(

        connection_params=StdioConnectionParams(

            server_params=StdioServerParameters(
                command=sys.executable,
                args=[str(SERVER_PATH)],
            ),

            timeout=30,
        ),

        tool_filter=[
            "add",
            "multiply",
        ],
    )

    try:

        tools = await toolset.get_tools()

        for tool in tools:

            print("Name:", tool.name)
            print("Class:", type(tool).__name__)

        names = {
            tool.name
            for tool in tools
        }

        assert names == {
            "add",
            "multiply",
        }

        print("\nTool filtering passed")

    finally:

        await toolset.close()


if __name__ == "__main__":

    asyncio.run(main())
