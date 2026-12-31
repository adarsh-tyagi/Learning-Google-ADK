
# Day 7 — Google ADK: Callbacks, Plugins, Guardrails and Human-in-the-Loop

## 1. Callbacks

Callbacks are functions automatically invoked at defined lifecycle points.

| Callback | Purpose | Override Type |
|---|---|---|
| before_agent_callback | Before agent execution | Content |
| after_agent_callback | After agent execution | Content |
| before_model_callback | Before model request | LlmResponse |
| after_model_callback | After model response | LlmResponse |
| before_tool_callback | Before tool execution | dict |
| after_tool_callback | After tool execution | dict |

Return None to continue normal execution.

Return an appropriate replacement object to override supported execution behaviour.

## 2. Agent Callbacks

```python
def before_agent(callback_context):
    print(callback_context.agent_name)
    return None


def after_agent(callback_context):
    print("Agent completed")
    return None
```

Registration:

```python
agent = Agent(
    name="hr_agent",
    model=MODEL,
    before_agent_callback=before_agent,
    after_agent_callback=after_agent
)
```

Use cases:

- Execution monitoring.
- Session initialization.
- Maintenance checks.
- Completion tracking.

After-agent callbacks are not guaranteed cleanup handlers for every failure path.

## 3. Model Callbacks

```python
def before_model(
    callback_context,
    llm_request
):
    return None


def after_model(
    callback_context,
    llm_response
):
    return None
```

Use cases:

- Input inspection.
- Context filtering.
- Model response caching.
- Token monitoring.
- Output validation.

Returning LlmResponse from before-model can bypass a model request.

## 4. Tool Callbacks

```python
def before_tool(
    tool,
    args,
    tool_context
):

    if not is_authorized(tool, args):

        return {
            "status": "error",
            "code": "ACCESS_DENIED"
        }

    return None
```

```python
def after_tool(
    tool,
    args,
    tool_context,
    tool_response
):

    return sanitize(tool_response)
```

Before-tool callbacks can prevent tool execution.

After-tool callbacks can modify output but cannot undo completed side effects.

## 5. Context

Provides access to:

- Agent name.
- Invocation ID.
- Scoped state.
- Memory.
- Artifacts.
- Runtime actions.
- Confirmation mechanisms.

Modern ADK provides a unified Context type.

ToolContext and CallbackContext remain compatibility names.

## 6. Plugins

Plugins provide reusable application-wide lifecycle hooks.

```python
from google.adk.plugins.base_plugin import BasePlugin


class AuditPlugin(BasePlugin):

    def __init__(self):

        super().__init__(
            name="audit_plugin"
        )
```

Register with Runner:

```python
runner = Runner(
    agent=root_agent,
    app_name="hr_app",
    session_service=session_service,
    plugins=[AuditPlugin()]
)
```

Plugins can also be registered through App.

Plugins generally execute before corresponding agent callbacks.

Use plugins for security, logging, monitoring and other cross-cutting responsibilities.

## 7. Guardrails

Guardrails enforce acceptable application behaviour.

Common guardrails:

- Input validation.
- Prompt injection detection.
- Tool authorization.
- Output validation.
- Data masking.
- Resource limits.
- Human approval.
- Audit logging.

System prompts alone are not security boundaries.

## 8. Prompt Injection

Direct injection:

Untrusted instructions supplied through user input.

Indirect injection:

Untrusted instructions embedded in documents, memories, tool results or external content.

Mitigation:

- Treat retrieved content as untrusted.
- Restrict available capabilities.
- Enforce backend authorization.
- Validate arguments.
- Minimize accessible data.
- Require approval for sensitive operations.

Regex screening alone is insufficient.

## 9. Authentication and Authorization

Authentication = Who is the caller?

Authorization = What can the caller do?

Never trust remembered employee IDs or LLM-generated roles as authenticated identity.

Use trusted backend principals and permission checks.

Apply least privilege.

## 10. Input and Output Validation

```python
class LeaveRequest(BaseModel):

    employee_id: str

    days: int = Field(
        ge=1,
        le=30,
        strict=True
    )
```

Pydantic validates structure and constraints.

Business correctness and authorization require separate checks.

Use deterministic code for arithmetic, permissions and transactional rules.

## 11. Sensitive Data Protection

- Retrieve only required data.
- Prefer explicit allowed response fields.
- Remove confidential fields before model access.
- Avoid logging secrets and private records.
- Protect session state, memory and artifacts.
- Validate sensitive streaming output before delivery.

After-tool masking is additional defence, not a substitute for authorization.

## 12. Human-in-the-Loop

HITL allows agents or workflows to obtain human intervention.

Examples:

- Confirmation.
- Approval.
- Review.
- Correction.
- Missing information.

Confirmation verifies user intent.

Approval authorizes a business operation.

They are not equivalent.

## 13. Tool Confirmation

```python
from google.adk.tools import FunctionTool

tool = FunctionTool(
    func=submit_leave,
    require_confirmation=True
)
```

Customized confirmation:

```python
tool_context.request_confirmation(
    hint="Confirm leave submission?",
    payload={"days": 3}
)
```

Check the corresponding tool confirmation before continuing.

Bind confirmations to the authenticated user and original intended operation.

## 14. Graph Human Input

ADK 2.x supports RequestInput.

```python
async def approval_node(node_input):

    yield RequestInput(
        message="Approve request?"
    )
```

The workflow can interrupt and resume through the supported runtime interface.

Handoff uses the resumed input as node output.

Re-entry executes the interrupted node again.

Resumption does not guarantee exactly-once external operations.

## 15. Secure Leave Workflow

Employee authentication
→ Validate ownership and request
→ Employee confirmation
→ Persist pending request
→ Separate HR approval
→ Recheck balance
→ Transactional deduction
→ Audit record

The LLM never directly authorizes the leave approval.

## 16. Idempotency and Transactions

Repeated approval must not deduct leave twice.

Use persistent request IDs and status checks.

```sql
UPDATE leave_balances

SET balance = balance - ?

WHERE employee_id = ?

AND balance >= ?
```

Deduction, approval status and audit record should be atomic.

Always revalidate business constraints when committing.

## 17. Audit Logging

Application logs:

- Execution duration.
- Model requests.
- Tool execution.
- Exceptions.

Audit logs:

- Actor identity.
- Operation.
- Resource identifier.
- Business decision.
- Timestamp.

Critical audit records should reflect actual committed operations.

## 18. ADK vs LangGraph

| LangGraph / LangChain | ADK |
|---|---|
| Agent middleware | Callbacks / Plugins |
| Tool middleware | Tool callbacks |
| Runtime context | Context |
| interrupt() | RequestInput / confirmation |
| Resume command | ADK resume mechanism |
| Validation node | Function node |

These are conceptual equivalents, not identical APIs.

## 19. Testing

Test security independently of the LLM:

- Invalid tool inputs.
- Unauthorized access.
- Sensitive data filtering.
- Approval permissions.
- Duplicate requests.
- Concurrent balance changes.
- Transaction rollback.
- Audit records.

Most security tests require no Gemini API calls.

## 20. Useful Commands

```bash
uv run adk run callback_demo

uv run adk web

uv run python init_leave_db.py

uv run python approve_leave.py

uv run python inspect_audit_logs.py

uv add --dev pytest

uv run pytest test_leave_service.py -v

uv run python inspect_guardrail_internals.py
```

## References

- https://adk.dev/callbacks/types-of-callbacks/
- https://adk.dev/plugins/
- https://adk.dev/context/
- https://adk.dev/tools-custom/confirmation/
- https://adk.dev/graphs/human-input/
- https://adk.dev/runtime/resume/
- https://github.com/google/adk-python

## Key Engineering Takeaway

The LLM may propose an action.

Trusted backend code decides whether that action is permitted.

Use callbacks and plugins for interception, deterministic code for enforcement, human approval for sensitive decisions and transactions for reliable side effects.

