
import asyncio

from mcp import Client


SERVER_URL = "http://127.0.0.1:8001/mcp"


async def main():

    async with Client(
        SERVER_URL,
        read_timeout_seconds=30,
    ) as client:

        print("Connected to HTTP MCP server")

        print(
            "Protocol version:",
            client.protocol_version,
        )

        response = await client.list_tools()

        for tool in response.tools:

            print("Tool:", tool.name)

        result = await client.call_tool(
            "multiply",
            arguments={
                "a": 12,
                "b": 8,
            },
        )

        print(
            "\nStructured result:",
            result.structured_content,
        )

        assert not result.is_error

        assert result.structured_content == {
            "result": 96
        }


if __name__ == "__main__":

    asyncio.run(main())
