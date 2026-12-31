import inspect

from importlib.metadata import version

from google.adk.agents import Agent

from google.adk.tools import (
    ToolContext,
    FunctionTool
)

from google.adk.plugins.base_plugin import (
    BasePlugin
)


print("ADK version:")

print(version("google-adk"))


print("\nAgent callback fields:")

for name in Agent.model_fields:

    if "callback" in name:

        print(
            name,
            Agent.model_fields[name].annotation
        )


print("\nPlugin callbacks:")

for name in dir(BasePlugin):

    if "callback" in name:

        method = getattr(
            BasePlugin,
            name
        )

        if callable(method):

            print(
                name,
                inspect.signature(method)
            )


print("\nConfirmation method:")

print(
    inspect.signature(
        ToolContext.request_confirmation
    )
)


print("\nFunctionTool constructor:")

print(
    inspect.signature(FunctionTool)
)