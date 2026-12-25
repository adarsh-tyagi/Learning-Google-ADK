
# Day 2 — Google ADK: Tools and Function Calling

## 1. Tools

A tool is an external capability that allows an agent to retrieve information or perform operations.

Examples:

- Database queries
- REST API calls
- Business logic
- Document retrieval
- Message publishing
- Other agents

The LLM selects and requests a tool. The ADK runtime executes it.

## 2. Function Calling Lifecycle

1. User sends a message.
2. ADK sends instructions, conversation context and tool declarations to the LLM.
3. LLM selects a tool and generates arguments.
4. ADK executes the Python function.
5. Tool returns its result.
6. ADK sends the result back to the LLM.
7. LLM generates a final response or requests additional tools.

A typical single-round tool interaction requires two LLM requests.

## 3. FunctionTool

ADK converts Python functions into agent-compatible tools.

Automatic wrapping:

```python
tools=[get_employee_details]
```

Explicit wrapping:

```python
from google.adk.tools import FunctionTool

tools=[
    FunctionTool(func=get_employee_details)
]
```

ADK generates tool declarations using:

- Function name
- Docstring
- Parameter names
- Type hints
- Default values

Clear tool definitions improve tool selection.

## 4. ToolContext

ToolContext provides runtime context to a tool.

```python
from google.adk.tools import ToolContext


def remember_employee(
    employee_id: str,
    tool_context: ToolContext
) -> dict:

    tool_context.state["employee_id"] = employee_id

    return {"status": "success"}
```

Retrieve state:

```python
employee_id = tool_context.state.get("employee_id")
```

ToolContext is injected automatically by ADK and is not supplied by the LLM.

It provides access to state, actions, execution identifiers and supporting services.

Conversation state is not an authentication mechanism.

## 5. Synchronous vs Asynchronous Tools

Synchronous:

```python
def calculate_salary(base: int, bonus: int) -> dict:
    return {"salary": base + bonus}
```

Asynchronous:

```python
import asyncio


async def get_employee(employee_id: str) -> dict:
    await asyncio.sleep(1)

    return {"employee_id": employee_id}
```

Use async tools for non-blocking network and database I/O.

Avoid blocking calls such as `time.sleep()` inside async functions.

Async does not automatically improve CPU-intensive operations.

## 6. Parallel Tool Execution

Independent tools may execute concurrently.

Sequential latency:

T = T1 + T2 + T3

Ideal parallel latency:

T = max(T1, T2, T3)

Dependent tools must execute in the appropriate order.

Parallel execution requires consideration of race conditions, rate limits, database connections and shared state.

## 7. Structured Inputs and Outputs

Three distinct concepts:

- Tool input schema: Expected function arguments.
- Tool output: Data returned by a function.
- Agent output schema: Structure of the final model response.

Pydantic example:

```python
from pydantic import BaseModel


class HRClassification(BaseModel):
    category: str
    employee_id: str | None = None
```

```python
root_agent = Agent(
    name="classifier",
    model=MODEL,
    output_schema=HRClassification,
    output_key="classification"
)
```

`output_schema` controls response structure, not factual correctness.

## 8. SQLite Integration

Application architecture:

User → Agent → Tools → Repository → Database

Use `aiosqlite` for asynchronous database operations.

```python
async with db.execute(
    "SELECT * FROM employees WHERE employee_id = ?",
    (employee_id,)
) as cursor:

    employee = await cursor.fetchone()
```

Separate tool logic from database access.

Use parameterized queries and restricted operations.

## 9. Error Handling

Return predictable structured errors:

```python
{
    "status": "error",
    "error_code": "EMPLOYEE_NOT_FOUND",
    "message": "Employee not found."
}
```

Important practices:

- Validate arguments.
- Use execution timeouts.
- Distinguish business and infrastructure errors.
- Log internal exceptions securely.
- Use bounded retries.
- Use idempotency for write operations.
- Enforce authorization outside the LLM.

## 10. Advanced Tool Types

| Tool | Purpose |
|---|---|
| FunctionTool | Execute Python functions |
| AgentTool | Invoke another agent |
| LongRunningFunctionTool | Long-running operations and resumption |
| MCP tools | Discover and execute external server tools |

Async tools and long-running tools are different concepts.

## 11. ADK vs LangChain

| LangChain / LangGraph | Google ADK |
|---|---|
| @tool | Automatic function wrapping |
| StructuredTool | FunctionTool |
| Tool runtime context | ToolContext |
| ToolNode | Integrated tool execution |
| ToolMessage | Function response event |
| with_structured_output | output_schema |

These are conceptual equivalents, not identical interfaces.

## 12. Useful Commands

```bash
uv add aiosqlite pydantic

uv run python init_db.py

uv run python test_tools_local.py

uv run adk web
```

Test Python tools directly before invoking them through Gemini to conserve API quota.

## 13. Key Engineering Takeaways

- The model requests tools; ADK executes them.
- Good function schemas improve agent reliability.
- ToolContext provides runtime state and context.
- Tools should have focused responsibilities.
- Separate business logic from data access.
- Use async for non-blocking I/O.
- Treat tool results as untrusted data.
- Agent instructions are not a security boundary.
- Use transactions and idempotency for write operations.
- Test tools independently of the LLM.

## References

- https://adk.dev/tools/function-tools/
- https://adk.dev/context/
- https://adk.dev/tools/performance/
- https://github.com/google/adk-python


