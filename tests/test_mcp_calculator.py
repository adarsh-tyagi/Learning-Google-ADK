import sys

from pathlib import Path

import pytest

from mcp import Client, StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SERVER_PATH = (
    PROJECT_ROOT
    / "mcp_servers"
    / "calculator_server.py"
)


@pytest.mark.asyncio
async def test_mcp_add():

    params = StdioServerParameters(

        command=sys.executable,

        args=[str(SERVER_PATH)],
    )

    async with Client(params) as client:

        discovered = await client.list_tools()

        names = {
            tool.name
            for tool in discovered.tools
        }

        assert "add" in names

        result = await client.call_tool(

            "add",

            arguments={
                "a": 10,
                "b": 20,
            },
        )

        assert not result.is_error

        assert result.structured_content == {
            "result": 30
        }