# Day 10 — Final ADK HR Assistant Project

## Architecture
- FastAPI authenticates users and creates ADK `Runner` requests.
- Supervisor agent performs LLM-driven delegation. A separate ADK 2.x `Workflow` demonstrates parallel fan-out/fan-in reports with `JoinNode`.
- Supervisor delegates to employee, leave and policy specialists.
- Policy specialist uses MCP `MCPServer` + ADK `McpToolset`.
- Employee-specific tools use `Context.user_id`; model input never chooses the employee ID.

## Persistence
- `DatabaseSessionService`: persistent ADK sessions.
- `SqliteMemoryService`: searchable cross-session conversation memory.
- Both share the HR SQLite database file.
- `FileArtifactService`: stores generated artifacts outside the database.

## Security and human approval
- MCP exposes only read-only policy/holiday data.
- Leave submission creates a `PENDING` record.
- Manager-only FastAPI endpoint approves/rejects.
- Approval and leave-balance deduction happen in one SQLite transaction.
- Never treat prompts or model-generated arguments as authorization.

## Operations
- `AuditPlugin`: logs agent/tool lifecycle metadata and model token counts.
- Pydantic tool result schema, agent `output_key` and `user:` state demonstrate typed outputs and state scopes.
- OpenTelemetry console exporter: local traces.
- REST `/chat` and SSE `/chat/stream`.
- Per-session asyncio lock serializes concurrent turns in one process.
- pytest tests business rules; ADK `EvalSet` checks agent response behavior.

## Run
```bash
pip install -e ".[dev,eval]"
python -m app.database
uvicorn app.api:app --reload
pytest -q
python -m scripts.run_eval
```

## Production gaps
Replace demo tokens with OIDC/JWT, SQLite with PostgreSQL, local artifacts with shared object storage, in-process locks with distributed coordination, and console traces with an OTLP collector. Add idempotency, rate limits, migrations, backup/restore, retention and security review.
