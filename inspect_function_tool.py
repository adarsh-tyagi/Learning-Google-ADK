import inspect

from google.adk.tools import FunctionTool
from google.adk.tools import ToolContext


def add(a: int, b: int) -> dict:
    """Add two integers."""

    return {"result": a + b}


addition_tool = FunctionTool(func=add)

print("Tool name:")
print(addition_tool.name)

print("\nTool description:")
print(addition_tool.description)

print("\nFunction signature:")
print(inspect.signature(add))

print("\nFunctionTool source:")
print(inspect.getfile(FunctionTool))

print("\nToolContext source:")
print(inspect.getfile(ToolContext))

print("\nFunctionTool execution signature:")
print(inspect.signature(FunctionTool.run_async))