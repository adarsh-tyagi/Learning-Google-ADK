# Interview walkthrough

## 60-second summary

I built a local multi-agent HR assistant using Google ADK 2.17.0 and MCP 2.4.1. FastAPI authenticates each caller and passes the authenticated employee ID to ADK as the session user ID. A supervisor delegates to employee, leave and policy agents. The policy agent retrieves read-only policy and holiday data through an MCP server. Private employee records are exposed only through tools that derive identity from ADK Context, so the LLM cannot select another employee's ID.

Leave submission creates a PENDING record. A separate manager-authenticated endpoint performs approval or rejection. The approval transaction updates the request and leave balance atomically. ADK sessions and searchable conversation memory persist in SQLite; artifacts are file-backed. I added an application plugin for lifecycle metadata, OTel spans, pytest and an ADK EvalSet smoke test.

## Follow-up questions

**Why separate policy MCP tools from employee tools?**  
MCP tool arguments are model-controlled. The MCP process is shared by the API, so passing an arbitrary employee ID would create a cross-user access risk. Policy data is safe to expose through MCP; private records use `Context.user_id`.

**Why not let the agent approve leave?**  
Approval is an authorization-sensitive business action. A manager must authenticate separately. The model may submit a request but cannot grant itself approval.

**Why SQLite?**  
It is free and useful for a single-process local portfolio project. Production concurrency, replication and operational requirements call for PostgreSQL or a managed relational database.

**How do you avoid double deduction?**  
The manager endpoint starts a write transaction, checks that the request is still PENDING, checks the balance, updates the balance and request status, writes an audit record, then commits. A second decision sees a non-pending status and fails.

**How is session isolation enforced?**  
The API derives user_id from the bearer token and uses `(app_name, user_id, session_id)` for session lookup. A session ID belonging to another user is not found under the caller's identity.

**What is the role of ADK Workflow vs the supervisor?**  
The supervisor handles semantic delegation. The separate `Workflow` demonstrates deterministic graph execution: profile and leave-data branches run in parallel, then a `JoinNode` combines them.

**What would you change for production?**  
OIDC/JWT, PostgreSQL, distributed locking, shared artifact storage, secret manager, rate limits, idempotency keys, database migrations, backup/restore, retention policies, OTLP collector, alerting, structured audit retention and security testing.
