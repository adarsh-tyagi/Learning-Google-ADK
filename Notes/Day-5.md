
# Day 5 — Google ADK: Multi-Agent Systems

## 1. Multi-Agent Architecture

A multi-agent system consists of specialized agents that collaborate to accomplish tasks.

Each agent can have its own model, instructions, tools and responsibilities.

Advantages:

- Separation of responsibilities.
- Focused instructions and capabilities.
- Modular development.
- Specialized task execution.

Disadvantages:

- Additional LLM calls and latency.
- Routing failures.
- State coordination complexity.
- More difficult debugging.

Multiple agents are not always better than a single agent.

## 2. Architecture Patterns

| Pattern | Purpose |
|---|---|
| Router | Select appropriate specialist |
| Supervisor | Coordinate and aggregate specialist results |
| Hierarchical | Multiple levels of agent responsibility |
| Sequential | Execute agents in fixed order |
| Parallel | Execute independent tasks concurrently |
| Generator–Reviewer | Iteratively generate and evaluate output |

## 3. Root Agent and Sub-Agents

```python
root_agent = Agent(
    name="supervisor",
    model=MODEL,
    sub_agents=[
        employee_agent,
        leave_agent
    ]
)
```

The root agent is the application entry point.

Sub-agents form parent-child relationships.

An attached agent instance can have only one parent in a traditional hierarchy.

Use agent factories when creating multiple independent hierarchies.

## 4. Agent Delegation

Traditional conversational delegation uses the framework's transfer mechanism.

Conceptually:

```python
transfer_to_agent(
    agent_name="leave_agent"
)
```

Execution lifecycle:

1. Parent receives request.
2. Model selects an eligible specialist.
3. Model requests transfer.
4. ADK processes transfer action.
5. Target agent executes.
6. Specialist responds.

Subsequent messages may remain with the active specialist.

## 5. Transfer Restrictions

```python
Agent(
    name="leave_agent",
    model=MODEL,

    disallow_transfer_to_parent=False,

    disallow_transfer_to_peers=True
)
```

These settings control eligible agent transfers.

They are routing controls, not authorization mechanisms.

## 6. AgentTool

AgentTool allows another agent to be invoked as a tool.

```python
from google.adk.tools.agent_tool import AgentTool

root_agent = Agent(
    name="supervisor",
    model=MODEL,

    tools=[
        AgentTool(agent=employee_agent),
        AgentTool(agent=leave_agent)
    ]
)
```

The specialist returns its result to the calling agent.

The supervisor can combine multiple specialist results.

`skip_summarization` can bypass supported model-based summarization when appropriate.

## 7. AgentTool vs Sub-Agent Transfer

| Sub-Agent Transfer | AgentTool |
|---|---|
| Transfers conversational control | Parent retains control |
| Specialist may respond directly | Specialist returns a tool result |
| Suitable for routing and handoffs | Suitable for delegated subtasks |
| Conversation may remain with specialist | Parent remains conversational owner |

## 8. Agent Communication

Agents can communicate through:

- Shared session state.
- AgentTool results.
- Conversation history.
- output_key.
- Artifacts.
- Memory retrieval.
- Structured input/output schemas.

Example:

```python
tool_context.state["employee_data"] = employee
```

Read from another compatible execution context:

```python
employee = tool_context.state.get(
    "employee_data"
)
```

Use distinct state keys and explicit communication contracts.

## 9. output_key

Stores an agent's relevant final result in state.

```python
employee_agent = Agent(
    name="employee_agent",
    model=MODEL,

    output_key="employee_result"
)
```

Another agent can reference:

```python
instruction="""
Generate a report using:
{employee_result?}
"""
```

Avoid multiple agents writing conflicting values to the same state key.

## 10. Structured Agent Communication

```python
from pydantic import BaseModel


class ClassificationInput(BaseModel):
    question: str


class ClassificationOutput(BaseModel):
    category: str
```

```python
classifier = Agent(
    name="classifier",
    model=MODEL,

    input_schema=ClassificationInput,

    output_schema=ClassificationOutput
)
```

Schemas improve structured communication and validation but do not guarantee factual correctness.

## 11. Modern Collaborative Agents

Newer ADK versions support additional operating modes.

```python
specialist = Agent(
    name="specialist",
    model=MODEL,
    mode="single_turn"
)
```

Single-turn agents perform delegated subtasks and return their results to the coordinator.

Task-mode collaboration supports more substantial delegated tasks.

Check installed ADK version compatibility.

## 12. HR Assistant Architecture

User → AgentExecutionService → Runner → HR Supervisor

Supervisor invokes:

- Employee Agent.
- Leave Agent.
- Policy Agent.
- Report Agent.

Shared infrastructure:

- Employee SQLite database.
- Persistent SQLite sessions.
- State.
- Memory.
- ArtifactService.

The supervisor produces one consolidated response.

## 13. Multi-Agent Events

Inspect transfer actions:

```python
if event.actions.transfer_to_agent:
    print(event.actions.transfer_to_agent)
```

Inspect function calls:

```python
for call in event.get_function_calls():
    print(call.name, call.args)
```

A final-response event from a specialist is not necessarily the final response of the complete application.

Define an appropriate response-selection policy.

## 14. Routing and Reliability

Common problems:

- Incorrect routing.
- Overlapping agent responsibilities.
- Delegation loops.
- State conflicts.
- Excessive LLM requests.
- Specialist failures.
- Duplicate responses.

Mitigation:

- Clear descriptions and instructions.
- Bounded execution.
- Distinct state keys.
- Structured error results.
- Timeouts and controlled retries.
- Deterministic routing where possible.
- Appropriate execution monitoring.

## 15. ADK vs LangGraph

| LangGraph | Google ADK |
|---|---|
| Supervisor node | Root supervisor |
| Specialist nodes | Specialist agents |
| Conditional edges | Transfers or graph routing |
| Handoff tools | Agent transfer |
| Tool-wrapped agents | AgentTool |
| Graph state | Session/workflow state |
| State updates | Context and EventActions |

Modern ADK also provides explicit graph-based workflows.

These are conceptual mappings, not identical interfaces.

## 16. Security and Engineering Best Practices

- Give each agent only relevant capabilities.
- Enforce authorization inside application services.
- Keep agent hierarchies shallow where possible.
- Prefer direct tools for simple deterministic operations.
- Avoid unnecessary agent delegation.
- Use explicit structured communication.
- Monitor model calls and execution latency.
- Handle partial failures without inventing data.
- Test specialists and supervisor independently.
- Multiple agents do not require separate microservices.

## 17. Useful Commands

```bash
uv run adk run delegation_demo

uv run adk run agent_tool_demo

uv run adk run structured_delegation_demo

uv run python inspect_multi_agent.py

uv run python main.py
```

## References

- https://adk.dev/
- https://github.com/google/adk-python
- https://github.com/google/adk-docs
- https://adk.dev/tools-custom/function-tools/

