
# Day 4 — Google ADK: Sessions, State, Memory and Artifacts

## 1. Core Concepts

| Component | Responsibility |
|---|---|
| Session | Individual conversation |
| Events | Conversation and execution history |
| State | Structured contextual information |
| Memory | Searchable knowledge from past interactions |
| Artifacts | File-like data and generated reports |

SessionService, MemoryService and ArtifactService have independent storage lifecycles.

## 2. Session

A session contains:

- Application name
- User ID
- Session ID
- State
- Events
- Last update time

A session is identified by:

```python
(app_name, user_id, session_id)
```

Important SessionService methods:

```python
create_session()
get_session()
list_sessions()
delete_session()
append_event()
```

## 3. Persistent Sessions

InMemorySessionService loses conversation data after process termination.

DatabaseSessionService supports persistent database-backed sessions.

```python
from google.adk.sessions import DatabaseSessionService

session_service = DatabaseSessionService(
    db_url="sqlite+aiosqlite:///./sessions.db"
)
```

Our project uses:

- employees.db — business data.
- sessions.db — conversation history and state.

## 4. State Scopes

| Key | Scope |
|---|---|
| employee_id | Current session |
| user:preference | User across sessions |
| app:company_name | All users of the application |
| temp:result | Current invocation |

Persistence depends on the configured session service.

Never store private user information in application-scoped state.

## 5. ToolContext

Provides tools with runtime context.

```python
from google.adk.tools import ToolContext


def remember_employee(
    employee_id: str,
    tool_context: ToolContext
) -> dict:

    tool_context.state["employee_id"] = employee_id

    return {"status": "success"}
```

ADK injects ToolContext automatically.

Newer ADK versions also provide a unified Context interface.

Use context-managed state updates instead of directly mutating retrieved session objects.

## 6. EventActions

State changes are tracked through event actions.

```python
from google.adk.events import EventActions

actions = EventActions(
    state_delta={
        "employee_id": "101"
    }
)
```

Backend applications can append an event containing state_delta to update state without invoking an LLM.

## 7. Dynamic Instructions and output_key

State can be referenced in agent instructions:

```python
instruction="""
Employee ID: {employee_id?}
Preference: {user:response_style?}
"""
```

The optional suffix allows missing values.

Save agent output in state:

```python
root_agent = Agent(
    name="hr_assistant",
    model=MODEL,
    output_key="last_response"
)
```

output_key is useful for passing results between agents and workflows.

## 8. MemoryService

Memory supports retrieving information across conversations.

```python
from google.adk.memory import InMemoryMemoryService

memory_service = InMemoryMemoryService()
```

Ingest a session:

```python
await memory_service.add_session_to_memory(
    session
)
```

Retrieve relevant memories:

```python
result = await memory_service.search_memory(
    app_name="hr_app",
    user_id="user_1",
    query="relocation"
)
```

Memory ingestion needs an explicit strategy or configured mechanism.

InMemoryMemoryService supports cross-session retrieval but does not survive restarts.

Persistent sessions do not automatically imply persistent memory.

## 9. Memory vs RAG

Both retrieve relevant context.

- RAG commonly retrieves documents and external knowledge.
- Agent memory commonly retrieves previous interactions and user-related information.

Memory may use keyword search, vector search or hybrid retrieval.

Embeddings are not mandatory.

## 10. Artifacts

Artifacts manage file-like content such as CSV reports, PDFs and images.

```python
from google.adk.artifacts import InMemoryArtifactService

artifact_service = InMemoryArtifactService()
```

Save an artifact inside a tool:

```python
from google.genai import types

artifact = types.Part.from_bytes(
    data=b"employee_id,name\n101,Rahul",
    mime_type="text/csv"
)

version = await tool_context.save_artifact(
    filename="report.csv",
    artifact=artifact
)
```

Keep artifact metadata in state, not large binary content.

Artifacts can support versioning and session/user scopes.

In-memory artifacts do not survive process termination.

## 11. Runner with Supporting Services

```python
runner = Runner(
    agent=root_agent,
    app_name="hr_app",
    session_service=session_service,
    memory_service=memory_service,
    artifact_service=artifact_service
)
```

Each service solves a separate storage or retrieval problem.

## 12. Context-Window Management

Growing history increases model-context consumption.

Common optimization strategies:

- Retain relevant recent messages.
- Extract important facts into state.
- Retrieve relevant memories.
- Limit tool response sizes.
- Store large files as artifacts.
- Summarize older conversation history.

ADK supports context compaction through App configuration in supported versions.

Compaction may require additional model calls and can lose information.

## 13. Security and User Isolation

- Authenticate users outside the LLM.
- Verify session ownership.
- Scope memory searches to the correct user.
- Never use remembered employee IDs as authentication.
- Do not store confidential user data in app: state.
- Treat retrieved memories as untrusted data.
- Apply retention and deletion policies across sessions, memory, artifacts and logs.

Deleting a session does not guarantee deletion from all other stores.

## 14. ADK vs LangGraph

| LangGraph | Google ADK |
|---|---|
| Thread ID | Session ID |
| Graph state | Session/workflow state |
| Checkpointer | Session service, partially equivalent |
| State updates | Context / EventActions |
| Long-term store | MemoryService |
| History summarization | Context compaction |

These are conceptual similarities, not identical persistence or resume semantics.

## 15. Useful Commands

```bash
uv add "google-adk[db]" aiosqlite

uv run python session_demo.py

uv run python state_scope_demo.py

uv run python memory_demo.py

uv run python artifact_demo.py

uv run python main.py
```

Offline service experiments do not consume Gemini API quota.

## 16. Key Engineering Takeaways

- Session represents a conversation.
- State stores structured information.
- Memory retrieves relevant historical knowledge.
- Artifacts store file-like content.
- Each storage service has independent persistence.
- State scopes determine visibility and lifetime.
- Context-managed changes are tracked through events.
- Separate business data from agent conversation storage.
- Manage context growth to reduce unnecessary tokens.
- Enforce security and authorization in backend code.

## References

- https://adk.dev/sessions/session/
- https://adk.dev/sessions/state/
- https://adk.dev/sessions/memory/
- https://adk.dev/artifacts/
- https://adk.dev/context/
- https://adk.dev/context/compaction/

