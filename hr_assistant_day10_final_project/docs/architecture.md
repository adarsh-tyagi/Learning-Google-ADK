# Architecture notes

## Request path

1. FastAPI validates the bearer token.
2. The token map produces a trusted principal (`user_id`, `role`).
3. FastAPI gets/creates an ADK session using both `app_name` and authenticated `user_id`.
4. `Runner.run_async()` emits ADK events.
5. The supervisor delegates to a specialist. A separate graph workflow can run deterministic report nodes in parallel.
6. Tools execute with `Context.user_id` or through the read-only MCP policy service.
7. The completed session is added to the user-scoped SQLite memory service.

## Why MCP is read-only

The MCP server is a separate process and its tool arguments are model-controlled. It therefore exposes policy/holiday information, not private employee records or approval operations. Private employee data is read through ADK tools that receive trusted `Context.user_id`.

## Why manager approval is an API operation

A leave request is a durable business process, not just a conversational confirmation. The request is committed as PENDING; the manager authenticates independently; the approval endpoint uses `BEGIN IMMEDIATE` and atomically changes status and deducts balance. This survives process restarts and keeps the model outside the authorization boundary.

## State, structured output and dependency boundaries

Specialist agents use `output_key` to publish their results to ADK session state. Leave submission stores the last request ID under `user:` state so it can be read across that employee's sessions. The leave tool returns a Pydantic model, making its output contract explicit. FastAPI lifespan acts as the composition root for Runner, session, memory and artifact services; the database module is the persistence adapter.

## Database tables

- `employees`
- `leave_balances`
- `leave_policies`
- `public_holidays`
- `leave_requests`
- `audit_logs`
- ADK-owned session and memory tables in the same SQLite file

## ADK 2.x graph example

`app/workflows/report_workflow.py` fans out from `START` to `load_profile` and `load_leave_data`, waits at `JoinNode`, then assembles one report. The supervisor remains a normal root chat agent; do not set a sub-agent `mode` on the root agent.

## ADK vs LangGraph

| Concern | Google ADK | LangGraph |
|---|---|---|
| Agent definition | `Agent` / `LlmAgent` | Runnable nodes, often model/tool nodes |
| Multi-agent delegation | Agent hierarchy / handoff | Graph edges, subgraphs, supervisor routing |
| Deterministic orchestration | ADK 2.x `Workflow` | `StateGraph` |
| Runtime context | ADK `Context` | Graph state + config |
| Session persistence | ADK SessionService | Checkpointer |
| Long-term memory | ADK MemoryService | External store / LangMem patterns |
| Tool integration | FunctionTool, MCP Toolset, AgentTool | ToolNode, MCP adapters, custom tools |
| Evaluation | ADK EvalSet / AgentEvaluator | LangSmith or custom evaluation |

They solve overlapping problems but are not drop-in replacements. ADK gives an integrated agent runtime and Google ecosystem; LangGraph offers a general graph runtime with a broad provider-neutral ecosystem.


## LangChain comparison

- A LangChain `@tool` or `StructuredTool` is closest to an ADK function tool: both expose typed function inputs to a model.
- LangChain's agent/runnable execution is conceptually closest to ADK `Agent` plus `Runner`; ADK additionally supplies its own session, memory, artifact, plugin and evaluation services.
- LangGraph `StateGraph` is the closest comparison to ADK 2.x `Workflow`: both model explicit nodes, edges, state and joins.
- LangChain's integrations can still be used behind ADK tools. Choosing ADK does not require replacing every LangChain component; keep components where they add value.


## FunctionTool vs McpToolset vs AgentTool vs A2A

| Mechanism | Use it when | This project
|---|---|
| FunctionTool / Python function tool | The operation is local application logic and can run inside the ADK process. | Employee profile, balance, leave submission and status. |
| `McpToolset` | A separate service publishes reusable tools through MCP. | Read-only leave policy and public holidays. |
| `AgentTool` | Another ADK agent should be invoked as one tool-like operation rather than through normal supervisor handoff. | Optional adapter example in `agent_tool_demo.py`. |
| A2A | Independent agents/services need a network protocol for agent-to-agent discovery and task exchange. | Not needed for this single-process demo; a future cross-team HR service could use it. |

The choice is about the boundary: local function, external tool server, nested agent-as-tool, or independent agent service.
