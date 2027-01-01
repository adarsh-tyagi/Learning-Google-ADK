# Multi-Agent HR Assistant — Google ADK 2.17.0 + MCP 2.4.1

A local, portfolio-ready HR assistant built with the Gemini Developer API, Google ADK, MCP, SQLite and FastAPI. It is designed to run locally without Vertex AI, GCP deployment, paid vector databases or hosted observability.

## What it demonstrates

- Multi-agent supervisor with employee, leave and policy specialists.
- ADK 2.x graph-based `Workflow` with deterministic parallel fan-out/fan-in report generation.
- MCP Python SDK 2.4.1 `MCPServer` over stdio, connected through ADK `McpToolset`.
- Read-only policy and holiday tools exposed through MCP.
- Employee-specific tools derive identity from ADK `Context.user_id`; the model never supplies an employee ID.
- Persistent ADK sessions (`DatabaseSessionService`) and long-term conversation memory (`SqliteMemoryService`) in the same SQLite file as HR domain data.
- File-backed ADK artifacts for generated leave summaries.
- App-level plugin for tool guardrails, audit metadata and token-usage logging.
- Pydantic structured tool output, `output_key` values and user/session state updates.
- FastAPI REST and SSE streaming endpoints with bearer-token authentication.
- Durable human approval through a manager-only API; pending requests survive restarts.
- SQLite transactions, indexes, parameterized queries and pytest regression tests.
- Optional ADK evaluation dataset and local OpenTelemetry console traces.

## Architecture

```mermaid
flowchart TD
    C[Employee Client] -->|Bearer token| API[FastAPI REST / SSE]
    API --> AUTH[Authentication + session ownership]
    AUTH --> RUNNER[ADK Runner]
    RUNNER --> SUP[HR Supervisor]
    WF[ADK 2.x Report Workflow] --> DB
    SUP --> EMP[Employee Agent]
    SUP --> LEAVE[Leave Agent]
    SUP --> POLICY[Policy Agent]
    EMP --> DB[(SQLite HR tables)]
    LEAVE --> DB
    POLICY --> MT[McpToolset]
    MT --> MCP[MCPServer stdio process]
    MCP --> DB
    RUNNER --> SESS[DatabaseSessionService]
    RUNNER --> MEM[SqliteMemoryService]
    RUNNER --> ART[FileArtifactService]
    MANAGER[Manager Client] -->|Manager bearer token| API
    API --> APPROVE[Manager approval endpoint]
    APPROVE --> DB
```

### Identity and trust boundaries

1. FastAPI authenticates the bearer token and derives the employee ID.
2. FastAPI passes that trusted ID as ADK's `user_id`.
3. Employee tools use `Context.user_id` and do not accept an employee ID argument from the model.
4. MCP exposes only general leave-policy and public-holiday data. It does not expose employee records or write/approval operations.
5. Leave submission creates a `PENDING` request. Only the manager-authenticated endpoint can approve or reject it.
6. Approval and balance deduction happen in one SQLite transaction.

This is a learning/portfolio authentication layer, not a production identity provider. Replace static demo tokens with OIDC/JWT verification and role/tenant claims before deployment.

## Version pins

- `google-adk==2.17.0`
- `mcp==2.4.1`
- Python 3.11+

The runtime installs ADK `mcp` and `db` extras: MCP transport support plus SQLAlchemy/aiosqlite for persistent sessions and SQLite memory. The graph sample uses ADK 2.x `Workflow` rather than the older prebuilt workflow-agent templates.

## 1. Setup on Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,eval]"
Copy-Item .env.example .env
```

Open `.env` and set your Google AI Studio API key. Keep `GOOGLE_GENAI_USE_VERTEXAI=FALSE`. The example defaults to `gemini-3.8-flash`; confirm it is available in your AI Studio project and remains marked free for your account. Older `gemini-2.5-flash` model IDs should not be used as the new-project default.

If you prefer `uv`:

```powershell
uv sync --extra dev --extra eval
Copy-Item .env.example .env
```

## 2. Initialize the local database

```powershell
python -m app.database
```

This creates the HR tables and two synthetic employees:
- Employee `101` — Rahul Sharma, Engineering.
- Employee `102` — Amit Verma, Finance.

Synthetic leave balances and policies are seeded for local testing only.

## 3. Start the API

```powershell
uvicorn app.api:app --reload
```

Open:
- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

The first policy question starts the MCP stdio child process through `McpToolset`.

## 4. Try the REST API

Employee 101:

```powershell
$headers = @{ Authorization = "Bearer dev-employee-101" }
Invoke-RestMethod http://127.0.0.1:8000/me -Headers $headers

$body = @{
  message = "What is my leave balance?"
} | ConvertTo-Json

$chat = Invoke-RestMethod http://127.0.0.1:8000/chat -Method Post -Headers $headers -ContentType "application/json" -Body $body
$chat
```

Ask about policy:

```powershell
$body = @{ message = "How many annual leave days do employees receive?" } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/chat -Method Post -Headers $headers -ContentType "application/json" -Body $body
```

Submit leave through chat:

```powershell
$body = @{
  message = "Please submit annual leave from 2027-03-10 to 2027-03-12 because of a family event."
} | ConvertTo-Json

Invoke-RestMethod http://127.0.0.1:8000/chat -Method Post -Headers $headers -ContentType "application/json" -Body $body
```

The result should be `PENDING`, not `APPROVED`.

Manager reviews pending requests:

```powershell
$managerHeaders = @{ Authorization = "Bearer dev-manager-token" }
Invoke-RestMethod http://127.0.0.1:8000/manager/leave-requests/pending -Headers $managerHeaders
```

Approve request 1 (replace with the returned request ID):

```powershell
$decision = @{ decision = "approved"; comment = "Approved by manager." } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/manager/leave-requests/1/decision -Method Post -Headers $managerHeaders -ContentType "application/json" -Body $decision
```

Employee checks status:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/leave-requests/mine -Headers $headers
```

## 5. SSE streaming

PowerShell example:

```powershell
curl.exe -N http://127.0.0.1:8000/chat/stream `
  -H "Authorization: Bearer dev-employee-101" `
  -H "Content-Type: application/json" `
  -d "{\"message\":\"Explain my leave balance and annual leave policy.\"}"
```

The stream emits text events and a final `done` event with the session ID. It intentionally does not expose raw tool arguments or full internal event payloads.

Run the ADK graph-based fan-out/fan-in report demo (uses synthetic employee `101`, no Gemini call):

```powershell
python -m scripts.run_report_workflow
```

## 6. Run tests and evaluation

Deterministic tests do not call Gemini:

```powershell
pytest -q
```

Run the optional ADK evaluation (uses Gemini API quota):

```powershell
python -m scripts.run_eval
```

The evaluation uses a small `EvalSet` and lexical response-match metric. It is a smoke test, not proof of correctness. Add more cases for wrong employee access, invalid dates, over-balance requests, policy grounding, manager-only approval and tool trajectories.

## 7. Storage layout

- `data/hr_assistant.db`: HR domain tables, ADK persistent sessions and ADK SQLite conversation memory.
- `data/artifacts/`: ADK file artifacts, scoped by app/user/session.

SQLite is suitable for this local single-instance learning project. For a multi-replica production deployment, use PostgreSQL or another managed transactional database, and a shared artifact store.

## 8. Docker

```bash
docker compose up --build
```

The Compose file mounts a named volume at `/app/data`. Provide `.env` locally; it is not copied into the image.

## 9. Design decisions and known limitations

- The demo counts calendar days, not working days. Production must use the company's holiday/weekend calendar and jurisdiction-specific rules.
- The demo uses static bearer tokens. Production must use a proper identity provider, short-lived JWTs, secret rotation and role/tenant claims. Application logs pseudonymize user IDs and never log raw prompts, leave reasons, tool arguments or tool results; the database still contains demo leave reasons and requires appropriate encryption/access controls in production.
- The MCP server is stdio and local to the API process. For a remote MCP service, use Streamable HTTP with proper OAuth/JWT verification and host/origin allowlists.
- MCP tools are read-only and non-sensitive by design. Never trust an arbitrary `X-User-ID` header as identity; authenticate and authorize at the server.
- A manager approval is a durable domain workflow in SQLite, not an ADK in-memory confirmation dialog. The pending request is committed before the manager acts, so it survives process restarts.
- SQLite serializes writes. Keep transactions short; use PostgreSQL for concurrent production workloads.
- The local console OTel exporter is for learning. In production, export OTLP to an approved collector/backend and apply retention, access-control and redaction policies.
- The Gemini free tier has rate and quota limits that can change. Keep prompts short, use one model, avoid unnecessary retries/evaluations, and check AI Studio usage. No GCP resources are required by this local setup.

## 10. Clean architecture and dependency boundaries

The project keeps the HTTP adapter (`api.py`), ADK agent/tool adapters (`agents/`, `tools.py`), MCP adapter (`mcp_server.py`), persistence implementation (`database.py`) and configuration (`config.py`) separate. FastAPI lifespan is the composition root: it creates the session, memory, artifact and runner services and places them in `app.state`. For a larger codebase, promote the database functions into an `HRRepository` protocol plus a concrete SQLite repository, then inject that repository into application services and tool factories. This small demo keeps the wiring compact while preserving those boundaries.

## 11. Senior-level interview explanation

"I built an HR assistant with a FastAPI boundary, ADK Runner and a supervisor that delegates to focused agents. The policy specialist gets read-only HR policy tools through MCP, while employee-specific tools use ADK Context.user_id derived from authenticated API identity. This avoids trusting model-generated employee IDs. Leave submission writes a PENDING request; a manager-only API performs the approval transaction and balance deduction atomically. ADK sessions and searchable conversation memory share a SQLite database with the HR domain tables, while binary/text artifacts use a file-backed artifact service. I added an app-level plugin for lifecycle audit metadata and tool guardrails, deterministic pytest tests, an ADK EvalSet smoke test, SSE streaming and OpenTelemetry spans. For production, I would replace static tokens and SQLite with OIDC/JWT plus PostgreSQL, shared artifact storage, distributed session locking, managed secrets, OTLP export, rate limiting, idempotency keys and deployment-level monitoring."

## 12. Final assessment

Use [`FINAL_ASSESSMENT.md`](FINAL_ASSESSMENT.md) as the final verification checklist.

## 13. Suggested GitHub presentation

Repository name: `google-adk-multi-agent-hr-assistant`

Suggested description: `A secure multi-agent HR assistant built with Google ADK 2.17.0, MCP 2.4.1, Gemini, SQLite and FastAPI.`

Before publishing:
- Replace all demo tokens and never commit `.env`.
- Keep only synthetic data.
- Add screenshots of `/docs`, an agent conversation, a pending request and manager approval.
- Record a short demo showing policy lookup via MCP and a leave request moving from PENDING to APPROVED.
- Commit a generated `uv.lock` after verifying the environment.
