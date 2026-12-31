
# Day 8 — Google ADK: MCP and External Tool Integration

## Environment

- Google ADK: 2.17.0
- MCP Python SDK: 2.4.1
- Gemini free-tier API
- Python + uv + SQLite
- All experiments run locally

```bash
uv add "google-adk[mcp]==2.17.0" "mcp==2.4.1"
```

ADK 2.17.0 declares support for MCP >=1.24,<3.

## 1. MCP Fundamentals

MCP = Model Context Protocol.

Standardizes how AI applications discover and interact with external capabilities.

MCP is an integration protocol, not an LLM or orchestration framework.

Architecture:

ADK Agent → McpToolset → MCPServer → Business Service → Database

Gemini selects tools. ADK handles MCP communication.

## 2. MCP 1.x vs MCP 2.x

| Old API | MCP 2.x |
|---|---|
| FastMCP | MCPServer |
| mcp.server.fastmcp | mcp.server.mcpserver |
| Manual ClientSession setup | Prefer Client |
| inputSchema | input_schema |
| structuredContent | structured_content |
| isError | is_error |
| streamablehttp_client | Client(url) |
| host/port in constructor | host/port in run() |
| get_context() | Inject Context |

ClientSession still exists as a lower-level abstraction.

## 3. MCP Architecture

| Component | Responsibility |
|---|---|
| Host | AI application |
| Client | Protocol communication |
| Server | External capabilities |
| Transport | Message delivery |

## 4. MCP Primitives

- Tools: Execute operations.
- Resources: Retrieve addressable contextual data.
- Prompts: Reusable interaction templates.

Important operations:

- tools/list
- tools/call
- resources/list
- resources/read
- prompts/list
- prompts/get

MCP uses JSON-RPC-based messages.

## 5. MCP 2.x Server

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Calculator")

@mcp.tool()
def add(a: int, b: int) -> int:
    return a + b

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

Type annotations generate tool schemas.

Sync handlers execute in worker threads in MCP 2.x.

Async handlers execute asynchronously.

The MCP server does not require an LLM.

## 6. MCP 2.x Client

```python
import asyncio
import sys

from mcp import Client, StdioServerParameters

async def main():

    params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"]
    )

    async with Client(params) as client:

        response = await client.list_tools()

        for tool in response.tools:
            print(tool.input_schema)

        result = await client.call_tool(
            "add",
            {"a": 10, "b": 20}
        )

        print(result.structured_content)

asyncio.run(main())
```

Client manages connection, protocol negotiation and cleanup.

Use sys.executable to preserve the correct Python environment.

## 7. Transports

| Transport | Purpose |
|---|---|
| Stdio | Local subprocess communication |
| Streamable HTTP | Independent HTTP services |
| Legacy SSE | Older MCP integrations |

Never write ordinary logs to stdout in stdio servers.

Use stderr.

HTTP server:

```python
mcp.run(
    transport="streamable-http",
    host="127.0.0.1",
    port=8001
)
```

HTTP client:

```python
async with Client(
    "http://127.0.0.1:8001/mcp"
) as client:

    result = await client.call_tool(
        "add",
        {"a": 10, "b": 20}
    )
```

## 8. ADK McpToolset

```python
import sys

from mcp import StdioServerParameters

from google.adk.tools.mcp_tool import (
    McpToolset,
    StdioConnectionParams
)

toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["server.py"]
        ),
        timeout=30
    ),
    tool_filter=["add"]
)
```

Register:

```python
root_agent = Agent(
    name="calculator",
    model=MODEL,
    tools=[toolset]
)
```

ADK handles MCP tool discovery and adaptation.

## 9. Internal Execution

User request
→ Discover MCP tools
→ Generate model function declarations
→ Gemini selects tool
→ ADK executes MCP call
→ MCPServer executes business function
→ ADK returns result to Gemini
→ Final response

MCP does not inherently reduce model calls.

## 10. Tool Discovery and Cleanup

```python
try:

    tools = await toolset.get_tools()

    for tool in tools:
        print(tool.name)

finally:

    await toolset.close()
```

Direct discovery requires no Gemini calls.

For Runner-managed resources, use Runner lifecycle cleanup.

## 11. Tool Filtering

```python
tool_filter=[
    "get_employee_profile",
    "get_my_leave_balance"
]
```

Benefits:

- Restrict agent-visible capabilities.
- Reduce unnecessary tool schemas.
- Improve specialist responsibilities.

Tool filtering is not authorization.

## 12. MCP Context

```python
from mcp.server.mcpserver import Context

@mcp.tool()
async def operation(ctx: Context):

    await ctx.report_progress(
        progress=1,
        total=1
    )

    return "completed"
```

MCP Context is different from ADK Context.

Do not use the removed MCPServer.get_context() method.

## 13. Resources and Prompts

```python
@mcp.resource("hr://policies/leave")
def policy():
    return "20 annual leave days"
```

```python
@mcp.prompt()
def summary(employee_id: str):
    return f"Summarize employee {employee_id}"
```

Client methods:

```python
await client.list_resources()

await client.read_resource(
    "hr://policies/leave"
)

await client.list_prompts()

await client.get_prompt(
    "summary",
    arguments={"employee_id": "101"}
)
```

External prompts and resources are not automatically trusted instructions.

## 14. Authentication and Security

- Obtain identity from trusted application code.
- Never trust model-generated roles.
- Enforce authorization inside MCPServer.
- Restrict tool capabilities.
- Minimize returned data.
- Isolate credentials and connections.
- Protect against indirect prompt injection.
- Use timeouts and idempotency.
- Avoid forwarding unnecessary secrets.

Local process-bound identity is not production authentication.

## 15. HR MCPServer

Exposed capabilities:

- get_employee_profile
- get_my_leave_balance
- get_leave_policy
- get_department_profiles

Reuse the existing employee repository and Day 7 leave service.

Enforce ownership and HR-admin checks server-side.

Do not expose approval or unrestricted database writes to the employee agent.

## 16. MCP vs Other Abstractions

| Abstraction | Purpose |
|---|---|
| FunctionTool | Local function execution |
| AgentTool | Specialist agent delegation |
| MCP | Standardized external capability access |
| A2A | Agent-to-agent interoperability |
| Workflow | Controlled execution structure |

Use the simplest abstraction that satisfies the requirement.

## 17. MCP vs LangGraph

ADK McpToolset and LangChain MCP adapters bridge MCP server tools into their respective framework tool abstractions.

The MCP server remains independent of both frameworks.

## 18. Debugging Order

1. Verify installed versions.
2. Test MCPServer using direct Client.
3. Test transport independently.
4. Inspect McpToolset discovery.
5. Test Gemini integration.
6. Test HR business operations.
7. Test multi-agent coordination.

Do not consume Gemini quota while debugging basic protocol errors.

## 19. Useful Commands

```bash
uv run python verify_mcp_environment.py

uv run python test_calculator_mcp.py

uv run python test_mcp_resources.py

uv run python mcp_servers/calculator_server.py --transport streamable-http

uv run python test_http_mcp.py

uv run python inspect_mcp_toolset.py

uv run adk run mcp_calculator_demo

uv run python test_hr_mcp.py

uv run adk run hr_mcp_agent

uv run adk run hr_mcp_multi_agent
```

## 20. Key Engineering Takeaways

- MCP separates business capabilities from AI frameworks.
- Use modern MCP 2.x APIs.
- MCPServer replaces FastMCP in the official SDK.
- Prefer Client for direct MCP testing.
- ADK 2.17.0 handles MCP SDK compatibility.
- Server-side authorization is mandatory.
- Manage connection lifecycle and identity isolation.
- MCP does not replace REST or deterministic business logic.
- Test independently of the LLM whenever possible.

## References

- https://py.sdk.modelcontextprotocol.io/migration/
- https://py.sdk.modelcontextprotocol.io/whats-new/
- https://py.sdk.modelcontextprotocol.io/v2/client/transports/
- https://github.com/google/adk-python/tree/v2.17.0
- https://modelcontextprotocol.io/

