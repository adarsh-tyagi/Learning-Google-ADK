
import asyncio
import sys

from pathlib import Path

from mcp import Client, StdioServerParameters


SERVER_PATH = (
    Path(__file__).resolve().parent
    / "mcp_servers"
    / "calculator_server.py"
)


async def main():

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
    )

    async with Client(params) as client:

        # Discover resources
        resources = await client.list_resources()

        print("Available resources:")

        for resource in resources.resources:

            print(resource.uri)

        # Read a resource
        document = await client.read_resource(
            "calculator://documentation"
        )

        print("\nResource response:")

        print(
            document.model_dump_json(indent=2)
        )

        # Discover prompts
        prompts = await client.list_prompts()

        print("\nAvailable prompts:")

        for prompt in prompts.prompts:

            print(prompt.name)

        # Retrieve a prompt
        prompt_result = await client.get_prompt(
            "calculation_prompt",
            arguments={
                "expression": "12 multiplied by 8"
            },
        )

        print("\nPrompt response:")

        print(
            prompt_result.model_dump_json(indent=2)
        )


if __name__ == "__main__":

    asyncio.run(main())
