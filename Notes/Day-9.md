
# Day 9 — Google ADK: Evaluation, Testing, Observability and FastAPI

## Environment

- Google ADK: 2.17.0
- MCP Python SDK: 2.4.1
- Gemini free-tier API
- FastAPI, SQLite, pytest, OpenTelemetry
- Local execution only

```bash
uv add "google-adk[mcp,eval]==2.17.0" "mcp==2.4.1"

uv add fastapi uvicorn httpx opentelemetry-api opentelemetry-sdk

uv add --dev pytest pytest-asyncio
```

## 1. AI Agent Testing

AI agents can produce different valid responses for the same input.

Evaluate:

- Factual correctness.
- Tool selection.
- Tool arguments.
- Routing accuracy.
- Groundedness.
- Business outcomes.
- Authorization.
- Response quality.

Testing pyramid:

Unit tests → MCP integration tests → Scripted agent tests → Live evaluations.

Prefer offline testing wherever possible.

## 2. ADK Evaluation

| Component | Purpose |
|---|---|
| EvalSet | Collection of evaluation cases |
| EvalCase | Evaluation conversation |
| Invocation | Individual user-agent interaction |
| SessionInput | Initial session configuration |
| AgentEvaluator | Automated evaluation |

```python
from google.adk.evaluation import AgentEvaluator

await AgentEvaluator.evaluate(
    agent_module="hr_mcp_agent",
    eval_dataset_file_path_or_dir="evaluation/hr_policy.test.json",
    num_runs=1
)
```

Inference executes the agent.

Evaluation scores its behaviour.

## 3. Evaluation Dataset

Golden datasets contain:

- User inputs.
- Expected responses.
- Expected tool calls.
- Initial session state.
- Expected business outcomes.

Use fixed synthetic data to avoid false regressions caused by changing database records.

## 4. Evaluation Criteria

```json
{
    "criteria": {
        "tool_trajectory_avg_score": 1.0,
        "response_match_score": 0.5
    }
}
```

Important metrics:

| Metric | Purpose |
|---|---|
| tool_trajectory_avg_score | Tool execution correctness |
| response_match_score | ROUGE-1 similarity |
| final_response_match_v2 | Semantic answer matching |
| rubric-based metrics | Custom quality criteria |

Deterministic scoring does not require a judge, but agent inference still uses model quota.

## 5. Tool Trajectory

Trajectory = Tool execution path.

Matching strategies:

- EXACT: Exact expected sequence.
- IN_ORDER: Required calls in order.
- ANY_ORDER: Required calls in flexible order.

Check tool arguments as well as names.

Trajectory metrics do not replace server authorization.

## 6. LLM-as-a-Judge

A model evaluates another model's output using reference facts and rubrics.

Advantages:

- Semantic comparison.
- Quality evaluation.
- Flexible criteria.

Limitations:

- Bias.
- Inconsistent judgements.
- Extra model usage.
- Potential prompt injection.

Prefer deterministic checks for authoritative numeric facts and security invariants.

## 7. Deterministic Testing

```python
from unittest.mock import AsyncMock

repository = AsyncMock()

repository.get_by_id.return_value = {
    "name": "Rahul"
}
```

Mock external dependencies.

Test business services, authorization, validation and idempotency independently.

Use before_model_callback to supply scripted LlmResponse objects for offline ADK orchestration tests.

Scripted tests do not prove actual model routing quality.

## 8. MCP 2.4.1 Testing

```python
from mcp import Client, StdioServerParameters

async with Client(params) as client:

    result = await client.call_tool(
        "add",
        {"a": 10, "b": 20}
    )

    assert not result.is_error

    assert result.structured_content == {
        "result": 30
    }
```

Test protocol success separately from business success.

## 9. Regression Testing

Compare new agent behaviour against an established evaluation baseline.

Changes to prompts, models, schemas and workflows can introduce regressions.

Use:

- Versioned datasets.
- Automated deterministic tests.
- Selective live evaluations.
- Calibrated quality gates.
- Mandatory security checks.

Never average away security violations.

## 10. Observability

Three pillars:

- Logs: Individual execution records.
- Metrics: Numerical measurements.
- Traces: Request execution journey.

Important agent metrics:

- Model calls.
- Input/output tokens.
- Tool latency.
- Request latency.
- Error rate.
- Routing accuracy.
- Evaluation quality.

## 11. Structured Logging

```python
log_event(
    "tool_completed",
    tool="get_leave_policy",
    duration_ms=42
)
```

Log safe metadata.

Avoid raw prompts, secrets, credentials and confidential tool payloads.

Application logs differ from durable business audit logs.

## 12. OpenTelemetry

Trace = Entire request journey.

Span = One operation within the trace.

```python
from opentelemetry import trace

tracer = trace.get_tracer("hr.api")

with tracer.start_as_current_span("hr.chat"):
    ...
```

Use a ConsoleSpanExporter for free local tracing.

P50 = Typical latency.

P95/P99 = Tail latency measurements.

TTFT differs from time to first execution event.

## 13. FastAPI Integration

Architecture:

API Client → FastAPI → AgentExecutionService → Runner → Agent → McpToolset → MCPServer → SQLite

Endpoints:

- GET /health
- POST /sessions
- GET /sessions/{session_id}
- POST /chat
- POST /chat/stream

## 14. Lifespan

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):

    service = AgentExecutionService()

    try:
        yield

    finally:
        await service.close()
```

Initialize resources at startup.

Release owned Runners and MCP resources at shutdown.

## 15. Authentication and Session Isolation

Never trust user IDs or roles supplied by the model or request body.

Derive identity from validated authentication credentials.

Session access must be scoped by:

- app_name
- user_id
- session_id

Do not share principal-bound MCP toolsets across different users.

Local bearer tokens are a learning mechanism, not complete production authentication.

## 16. Runner Execution

```python
from google.adk.agents.run_config import RunConfig

config = RunConfig(max_llm_calls=8)

async for event in runner.run_async(
    user_id=user_id,
    session_id=session_id,
    new_message=message,
    run_config=config
):
    ...
```

Consume the event stream safely.

Distinguish intermediate events, partial events and final responses.

Close the Runner when its owner shuts down.

## 17. SSE Streaming

```python
from fastapi.responses import StreamingResponse

return StreamingResponse(
    generate(),
    media_type="text/event-stream"
)
```

SSE format:

event: message

data: {"text":"Response"}

Events end with a blank line.

Progress event streaming and token streaming are different.

After HTTP headers are sent, communicate failures using SSE error events.

## 18. Concurrency

| Mechanism | Purpose |
|---|---|
| Semaphore | Limit simultaneous operations |
| Lock | Prevent overlapping resource access |
| Rate limiter | Limit usage over time |
| Timeout | Bound execution duration |
| Queue | Schedule pending requests |

Use per-user or per-session coordination.

In-process asyncio locks do not coordinate multiple server workers.

## 19. MCP Lifecycle

Direct client:

```python
async with Client(params) as client:
    ...
```

Independent toolset:

```python
await toolset.close()
```

Runner-managed resources:

```python
await runner.close()
```

Define clear resource ownership.

Use bounded retries and idempotency for uncertain write outcomes.

## 20. API Testing

Use FastAPI dependency overrides to replace the real execution service with a fake.

Test:

- Authentication.
- Request validation.
- Session ownership.
- Response contracts.
- Exceptions.
- Streaming behaviour.

Mocked API tests do not replace full integration tests.

## 21. ADK vs LangGraph

| LangGraph / LangSmith | ADK |
|---|---|
| Dataset | EvalSet |
| Evaluation example | EvalCase |
| Evaluator | ADK evaluation criteria |
| graph.ainvoke | Runner.run_async |
| graph.astream | Runner event streaming |
| Checkpointer | Session persistence and recovery |
| Middleware | Callbacks and plugins |
| Tracing | OpenTelemetry / ADK traces |

These are conceptual comparisons.

## 22. Useful Commands

```bash
uv run python verify_day9_environment.py

uv run python validate_eval_dataset.py

uv run adk eval hr_mcp_agent evaluation/hr_policy.test.json --config_file_path=evaluation/test_config.json

uv run pytest tests/ -v

uv run python tracing_demo.py

uv run uvicorn api:app --host 127.0.0.1 --port 8000

uv run python test_streaming_api.py
```

Enable live evaluations explicitly:

```powershell
$env:RUN_LIVE_EVALS="1"

uv run pytest tests/test_agent_evaluation.py -v

Remove-Item Env:RUN_LIVE_EVALS
```

## 23. Key Engineering Takeaways

- Test deterministic logic before testing model behaviour.
- Use multiple complementary evaluation metrics.
- Keep live evaluations small to conserve quota.
- Observe model calls, tools, tokens and latency.
- Authenticate outside the LLM.
- Isolate sessions and principal-bound MCP connections.
- Manage Runner resources through application lifespan.
- Never rely on model judgement for business authorization.
- Use concurrency limits, timeouts and reliable cleanup.

## References

- https://github.com/google/adk-python/tree/v2.17.0
- https://adk.dev/evaluate/
- https://fastapi.tiangolo.com/
- https://opentelemetry.io/docs/languages/python/
- https://docs.pytest.org/
- https://py.sdk.modelcontextprotocol.io/

