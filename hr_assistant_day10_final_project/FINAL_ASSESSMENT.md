# Day 10 — Final project assessment

Mark each item only after testing it locally.

## Setup and runtime
- [ ] Python 3.11+ environment created.
- [ ] `google-adk==2.17.0` and `mcp==2.4.1` installed.
- [ ] Gemini API key is loaded from `.env`, not source code.
- [ ] HR database initialized and API health check succeeds.
- [ ] MCP stdio server starts through `McpToolset` when policy tools are called.

## Agent behavior
- [ ] Supervisor routes profile, leave, and policy questions to the right specialist.
- [ ] Employee 101 can see only employee 101's records.
- [ ] Employee 102 can see only employee 102's records.
- [ ] Policy answers use the MCP policy tool rather than invented values.
- [ ] Agent never claims a pending request is approved.
- [ ] Conversation memory search is scoped to the authenticated user.
- [ ] Leave summary artifact is saved successfully.

## Security and human approval
- [ ] Employee token cannot access manager endpoints.
- [ ] Model cannot choose an arbitrary employee ID for profile/balance tools.
- [ ] Leave request starts as `PENDING`.
- [ ] Only manager token can approve/reject.
- [ ] Approval deducts balance exactly once.
- [ ] Rejection does not deduct balance.
- [ ] Repeated decision on a non-pending request is rejected.
- [ ] Logs do not contain raw prompts, leave reasons, tool arguments or API keys.

## Reliability and operations
- [ ] Two requests in the same session are serialized by the local lock.
- [ ] Different users can use separate sessions.
- [ ] SSE endpoint streams events and ends with a session ID.
- [ ] SQLite data survives API restart.
- [ ] `pytest -q` passes without calling Gemini.
- [ ] `python -m scripts.run_report_workflow` runs the graph fan-out/fan-in example.
- [ ] ADK evaluation runs with one small free-tier call.
- [ ] OpenTelemetry spans are visible in local console output.
- [ ] Docker image builds and the data volume persists.

## Senior-level discussion
Be ready to explain: why the MCP server is read-only; why user identity comes from `Context.user_id`; why manager approval is outside the LLM; how the transaction prevents double deduction; how session ownership is checked; how memory differs from session history; why SQLite is only a local single-instance choice; and how you would migrate to PostgreSQL, OIDC/JWT, shared artifact storage and distributed locks.

## Pass criteria
A strong portfolio result means all security/approval tests pass, the deterministic test suite is green, the MCP policy agent works, the API streams, and you can explain the production gaps without claiming the demo is already production-ready.
