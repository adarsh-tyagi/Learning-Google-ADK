import inspect

from mcp import Client

from mcp.server.mcpserver import MCPServer

from google.adk.tools.mcp_tool import (
    McpToolset
)


for cls in [
    Client,
    MCPServer,
    McpToolset
]:

    print("\nClass:", cls.__name__)

    print("Source:", inspect.getfile(cls))

    print(
        "Signature:",
        inspect.signature(cls)
    )


print(
    "\nClient.call_tool:",
    inspect.signature(Client.call_tool)
)


print(
    "\nClient.list_tools:",
    inspect.signature(Client.list_tools)
)


print(
    "\nMcpToolset.get_tools:",
    inspect.signature(McpToolset.get_tools)
)


print(
    "\nMcpToolset.close:",
    inspect.signature(McpToolset.close)
)