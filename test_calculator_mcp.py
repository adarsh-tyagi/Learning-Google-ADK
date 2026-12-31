
import asyncio
import sys

from pathlib import Path

from mcp import Client, StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parent

SERVER_PATH = (
    PROJECT_ROOT
    / "mcp_servers"
    / "calculator_server.py"
)


async def main():

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        cwd=str(PROJECT_ROOT),
    )

    async with Client(params) as client:

        print("Connected to MCP server")

        print(
            "Protocol version:",
            client.protocol_version,
        )

        # Discover tools
        response = await client.list_tools()

        print("\nAvailable tools:")

        for tool in response.tools:

            print("\nName:", tool.name)
            print("Description:", tool.description)
            print("Input schema:", tool.input_schema)

        # Execute a tool
        result = await client.call_tool(
            "add",
            arguments={
                "a": 10,
                "b": 20,
            },
        )

        print("\nComplete response:")

        print(
            result.model_dump_json(indent=2)
        )

        print(
            "\nStructured result:",
            result.structured_content,
        )

        print(
            "Is error:",
            result.is_error,
        )

        assert not result.is_error

        assert result.structured_content == {
            "result": 30
        }

    print("\nMCP connection closed")


if __name__ == "__main__":

    asyncio.run(main())
