
# Day 6 — Google ADK: Workflow Orchestration

## 1. Workflow Orchestration

Workflow orchestration coordinates agents, functions and tools according to execution dependencies and conditions.

| Autonomous | Deterministic |
|---|---|
| LLM decides execution | Developer defines execution |
| Flexible routing | Predictable control flow |
| Additional model calls | Routing may require no LLM |
| General-purpose agents | Structured business processes |

Prefer deterministic code for business rules and LLMs for reasoning or generation.

## 2. Traditional Workflow Agents

| Agent | Responsibility |
|---|---|
| SequentialAgent | Executes children in order |
| ParallelAgent | Executes independent children concurrently |
| LoopAgent | Repeats children until termination |
| Custom BaseAgent | Developer-defined execution logic |

These template workflow classes are deprecated in ADK Python 2.x. Prefer Workflow for new applications.

## 3. SequentialAgent

```python
from google.adk.agents import SequentialAgent

root_agent = SequentialAgent(
    name="pipeline",
    sub_agents=[agent_a, agent_b, agent_c]
)
```

Each stage completes before the next begins.

Agents commonly communicate using output_key and session state.

```python
output_key="employee_data"
```

Another agent reads:

```python
instruction="Process {employee_data}"
```

## 4. ParallelAgent

```python
from google.adk.agents import ParallelAgent

root_agent = ParallelAgent(
    name="parallel_workflow",
    sub_agents=[agent_a, agent_b]
)
```

Independent operations execute concurrently.

Sequential latency = sum of individual durations.

Ideal parallel latency = maximum individual duration.

Use distinct state keys to avoid conflicting writes.

Parallelism reduces latency but does not necessarily reduce model calls.

## 5. LoopAgent

```python
from google.adk.agents import LoopAgent

root_agent = LoopAgent(
    name="review_loop",
    sub_agents=[writer, reviewer],
    max_iterations=3
)
```

Early termination:

```python
def exit_loop(tool_context: ToolContext) -> dict:

    tool_context.actions.escalate = True

    return {"status": "completed"}
```

Maximum iteration exhaustion does not imply successful validation.

## 6. Custom Agents

Extend BaseAgent for traditional custom control flow.

```python
class CustomAgent(BaseAgent):

    async def _run_async_impl(self, ctx):

        async for event in self.child.run_async(ctx):

            yield event
```

Use Python conditions, loops and asynchronous execution.

For new projects, consider graph function nodes and dynamic workflows instead.

## 7. Generator–Reviewer Pattern

Generator → Reviewer → Approve or Refine

Always define:

- Quality requirements.
- Termination condition.
- Maximum iterations.
- Failure outcome.

Use Python for arithmetic, schema and business-rule validation.

Use LLM evaluation for semantic quality when necessary.

## 8. ADK 2.x Workflow

Modern ADK supports graph-based orchestration.

```python
from google.adk import Workflow
from google.adk.workflow import START


def normalize(node_input: str) -> str:

    return node_input.strip()


def format_result(node_input: str) -> str:

    return f"Result: {node_input}"


root_agent = Workflow(
    name="pipeline",
    edges=[
        (START, normalize, format_result)
    ]
)
```

Nodes may be Python functions, agents, tools or nested workflows.

Function-only workflows consume no LLM API calls.

## 9. Graph Data Handling

Node output becomes downstream node input.

Use type hints and Pydantic schemas for explicit contracts.

Prefer explicit node data flow for intermediate computation.

Use session state for shared or persistent context.

## 10. Conditional Routing

```python
from google.adk import Event


def route_request(node_input):

    if is_valid(node_input):

        return Event(
            route="success",
            output=node_input
        )

    return Event(
        route="failure",
        output=node_input
    )
```

Graph configuration:

```python
edges=[
    (
        START,
        route_request,
        {
            "success": success_node,
            "failure": failure_node
        }
    )
]
```

Event.route selects the execution path.

Event.output carries node data.

## 11. Fan-Out and Fan-In

Fan-out splits execution into parallel branches.

Fan-in synchronizes and aggregates results.

```python
from google.adk.workflow import JoinNode

join = JoinNode(name="join")

root_agent = Workflow(
    name="parallel_graph",

    edges=[
        (
            START,
            (task_a, task_b, task_c),
            join,
            aggregator
        )
    ]
)
```

JoinNode provides aggregated branch outputs to the successor.

## 12. Graph Loops

Conditional back-edges can repeat earlier nodes.

```python
edges=[
    (START, generate, review),

    (
        review,
        {
            "retry": generate,
            "approved": finalize,
            "exhausted": failure
        }
    )
]
```

Maintain explicit iteration limits and termination conditions.

Unconditional graph cycles are invalid.

## 13. Static vs Dynamic Workflows

Static workflows declare dependencies beforehand.

Dynamic workflows schedule nodes at runtime using supported context APIs such as ctx.run_node().

Use static workflows when the business process is predictable.

## 14. HR Report Workflow

Department input
→ Retrieve SQLite records
→ Conditional validation
→ Calculate statistics
→ Validate report
→ LLM narrative summary
→ Generate CSV artifact
→ Return final report

Authoritative numerical data comes from Python, not the model.

Use temporary state for validated intermediate data.

Use persistent state for report metadata.

## 15. Reliability

- Bound model calls and iterations.
- Use workflow and tool timeouts.
- Distinguish business failures from infrastructure failures.
- Use explicit error routes.
- Implement idempotency for side effects.
- Limit concurrency appropriately.
- Do not treat workflow completion as proof of validation.
- Test deterministic nodes without invoking Gemini.

Retry handles execution failures.

Refinement handles output-quality problems.

## 16. ADK vs LangGraph

| LangGraph | ADK 2.x |
|---|---|
| StateGraph | Workflow |
| Node | Function / agent / tool |
| add_edge | Unconditional edge |
| add_conditional_edges | Routing map |
| Graph state | Node data and session state |
| Parallel branches | Fan-out |
| Aggregation | JoinNode |
| astream | Runner event stream |

Both support graph-based orchestration, but runtime and persistence semantics differ.

## 17. Useful Commands

```bash
uv run adk run sequential_demo

uv run adk run parallel_demo

uv run adk run loop_demo

uv run adk run graph_demo

uv run adk run conditional_demo

uv run adk run fan_out_demo

uv run python run_hr_workflow.py

uv run python test_workflow_nodes.py
```

Check ADK version:

```bash
uv run python -c "from importlib.metadata import version; print(version('google-adk'))"
```

## 18. Key Engineering Takeaways

- Use LLM-driven routing only where reasoning is necessary.
- Use deterministic workflows for structured business processes.
- Separate execution control from model-generated output.
- Prefer modern Workflow APIs for new ADK applications.
- Use typed inputs and outputs between nodes.
- Execute independent operations concurrently.
- Bound loops, retries and runtime.
- Validate results before performing side effects.
- Replace unnecessary LLM calls with ordinary Python.
- Workflow recovery does not remove the need for idempotency.

## References

- https://adk.dev/graphs/
- https://adk.dev/graphs/routes/
- https://adk.dev/graphs/data-handling/
- https://adk.dev/workflows/patterns/
- https://adk.dev/2.0/adk-python/
- https://github.com/google/adk-python

