
# Day 3 — Google ADK: Runner, Events and Agent Execution

## 1. Runner

Runner is the execution orchestrator responsible for:

- Session lookup
- Invocation context creation
- Agent execution
- Event processing
- State update coordination
- Supporting service integration
- Execution streaming and cleanup

Agent defines behaviour; Runner manages execution.

```python
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name="hr_app",
    session_service=session_service
)
```

## 2. Runner vs InMemoryRunner

| Runner | InMemoryRunner |
|---|---|
| Explicit service configuration | Convenient in-memory services |
| Supports custom persistence | No durable persistence by default |
| Suitable for production configuration | Suitable for development and testing |

```python
from google.adk.runners import InMemoryRunner

runner = InMemoryRunner(
    agent=root_agent,
    app_name="hr_app"
)
```

## 3. Execution Lifecycle

1. Application receives user message.
2. Runner retrieves the session.
3. ADK creates InvocationContext.
4. User message is processed.
5. Agent invokes the LLM.
6. Requested tools are executed.
7. Tool results are provided to the model.
8. Events and applicable state updates are processed.
9. Application receives the final response.

One invocation can contain multiple LLM calls and events.

## 4. Session vs Invocation vs Event

| Concept | Meaning |
|---|---|
| Session | Individual conversation |
| Invocation | Particular agent execution |
| Event | Individual execution activity |

One session can contain multiple invocations.

One invocation can contain multiple events.

## 5. InvocationContext

Execution-scoped context containing references to:

- Current agent
- Session
- Invocation ID
- User content
- RunConfig
- Supporting services
- Execution branch

ADK creates it internally.

Tools and callbacks access specialized context interfaces. Newer ADK versions also provide a unified Context interface.

## 6. Events

Events represent activities during agent execution.

Important fields:

- `id`
- `author`
- `invocation_id`
- `content`
- `actions`
- `partial`
- `usage_metadata`

Important methods:

```python
event.get_function_calls()

event.get_function_responses()

event.is_final_response()
```

A final response event does not necessarily indicate the end of an entire multi-agent workflow.

## 7. EventActions

EventActions describes runtime actions associated with an event.

Important fields:

- `state_delta`
- `artifact_delta`
- `transfer_to_agent`
- `escalate`
- Supported authentication and confirmation requests

```python
tool_context.state["employee_id"] = "101"
```

Conceptually produces:

```python
state_delta = {
    "employee_id": "101"
}
```

The runtime processes tracked state changes through events.

Prefer context-managed state updates over direct session mutation.

## 8. Asynchronous Generators

| Type | Consumer |
|---|---|
| Normal function | Function call |
| Generator | for |
| Coroutine | await |
| Async generator | async for |

```python
async for event in runner.run_async(
    user_id=user_id,
    session_id=session_id,
    new_message=message
):
    print(event)
```

`run_async()` is consumed as an asynchronous generator, not an ordinary awaited coroutine.

## 9. RunConfig

Controls invocation-level runtime settings.

```python
from google.adk.agents.run_config import (
    RunConfig,
    StreamingMode
)

config = RunConfig(
    streaming_mode=StreamingMode.NONE,
    max_llm_calls=5
)
```

Important settings:

- `streaming_mode`
- `max_llm_calls`
- Supported response modalities
- Supported session-loading configuration

`max_llm_calls` limits model calls per invocation, not daily API quota.

## 10. Streaming

Event streaming and token streaming are different.

- Event streaming: execution activities.
- Token streaming: incremental model content.

```python
config = RunConfig(
    streaming_mode=StreamingMode.SSE
)
```

Partial events:

```python
if event.partial:
    # Handle incremental output
    pass
```

Avoid printing both partial text and the same aggregated final response.

Bidirectional Live API execution uses `run_live()` and additional live infrastructure.

## 11. Basic Programmatic Execution

```python
from google.genai import types

message = types.Content(
    role="user",
    parts=[types.Part(text="Hello")]
)

async for event in runner.run_async(
    user_id="user_1",
    session_id="session_1",
    new_message=message,
    run_config=config
):

    if event.is_final_response():

        for part in getattr(
            event.content, "parts", []
        ) or []:

            if part.text and not getattr(
                part, "thought", False
            ):
                print(part.text)
```

The relevant session must exist or be created through a supported Runner configuration.

## 12. Concurrent Execution

Different sessions can execute concurrently.

Requests to the same session may require serialization to prevent conflicting state updates.

```python
lock = asyncio.Lock()

async with lock:
    await execute_request()
```

Limit total concurrency:

```python
semaphore = asyncio.Semaphore(3)

async with semaphore:
    await execute_request()
```

Lock protects a shared resource.

Semaphore limits concurrent resource usage.

Process-local locks do not coordinate distributed application instances.

## 13. Reliability Controls

| Control | Purpose |
|---|---|
| max_llm_calls | Bound model calls |
| asyncio.timeout | Invocation deadline |
| Tool timeout | Bound external tool execution |
| Lock | Serialize conflicting requests |
| Semaphore | Limit concurrency |
| Rate limiter | Control request frequency |
| Idempotency | Prevent duplicate write effects |
| Cancellation | Stop unnecessary execution |

```python
async with asyncio.timeout(30):
    response = await service.ask(...)
```

Retrying an entire invocation may repeat completed tool operations.

Cancellation does not automatically undo external side effects.

## 14. Reusable Execution Service

Architecture:

Application → AgentExecutionService → Runner → Agent → Tools → Database

Responsibilities:

- Create and retrieve sessions.
- Reuse Runner and session service.
- Expose event streams.
- Extract final user-facing responses.
- Control same-session concurrency.
- Configure runtime limits.
- Close resources correctly.

Employee data storage and conversation storage are separate responsibilities.

## 15. Monitoring

Important execution metrics:

- Invocation duration
- Invocation ID
- Event count
- Tool calls and failures
- Available token usage metadata
- Time to first text
- Error rate

Avoid logging confidential information.

Reconcile application token metrics with provider usage reports.

## 16. ADK vs LangGraph

| LangGraph | Google ADK |
|---|---|
| Compiled graph | Executable agent/workflow |
| astream() | run_async() |
| Thread ID | Session ID, conceptually |
| Runtime context | InvocationContext |
| Stream updates | Events |
| Checkpointer | Session service, partially equivalent |
| Execution config | RunConfig |

These are conceptual similarities, not identical execution or persistence semantics.

## 17. Useful Commands

```bash
uv run python inspect_events.py

uv run python stream_agent.py

uv run python main.py

uv run python concurrent_requests.py

uv run python inspect_runtime.py
```

## 18. Key Engineering Takeaways

- Agent definition and execution are separate.
- Runner coordinates execution.
- One session can contain many invocations.
- One invocation can generate many events.
- EventActions carries tracked runtime changes.
- Async generators enable incremental event consumption.
- Streaming output must avoid duplication.
- Reuse Runner rather than creating one per request.
- Protect shared session state from conflicting execution.
- Bound model calls, concurrency and request duration.
- Retry write operations only with appropriate idempotency.
- Close event generators and Runner resources.

## References

- https://adk.dev/runtime/event-loop/
- https://adk.dev/runtime/runconfig/
- https://adk.dev/context/
- https://github.com/google/adk-python

