
import argparse
import logging
import sys

from mcp.server.mcpserver import MCPServer, Context


logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
)

logger = logging.getLogger(__name__)


mcp = MCPServer(
    name="Calculator MCP Server",
    version="1.0.0",
    instructions="Provides basic arithmetic operations.",
)


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""

    return a + b


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract b from a."""

    return a - b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""

    return a * b


@mcp.tool()
def divide(a: float, b: float) -> dict:
    """Divide a by b."""

    if b == 0:
        return {
            "status": "error",
            "message": "Division by zero is not allowed.",
        }

    return {
        "status": "success",
        "result": a / b,
    }


@mcp.resource("calculator://documentation")
def calculator_documentation() -> str:
    """Return calculator documentation."""

    return (
        "Available operations: add, subtract, "
        "multiply and divide."
    )


@mcp.prompt()
def calculation_prompt(expression: str) -> str:
    """Create a calculation prompt."""

    return (
        f"Calculate {expression} using "
        "the available calculator tools."
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--transport",
        choices=[
            "stdio",
            "streamable-http",
            "sse",
        ],
        default="stdio",
    )

    args = parser.parse_args()

    logger.info(
        "Starting calculator server: %s",
        args.transport,
    )

    if args.transport == "stdio":

        mcp.run(transport="stdio")

    elif args.transport == "streamable-http":

        mcp.run(
            transport="streamable-http",
            host="127.0.0.1",
            port=8001,
        )

    else:

        mcp.run(
            transport="sse",
            host="127.0.0.1",
            port=8001,
        )
