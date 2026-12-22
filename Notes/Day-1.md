
# Day 1 — Google ADK Fundamentals

## 1. What is Google ADK?

Google Agent Development Kit (ADK) is an open-source framework for building, orchestrating, testing and deploying AI agents.

It provides built-in support for:

- LLM integration
- Tools and function calling
- Multi-agent orchestration
- Session, state and memory management
- Callbacks and guardrails
- Agent evaluation and debugging

ADK is a framework, not an LLM. It can run locally without paid Google Cloud infrastructure.

## 2. LLM vs AI Agent

An LLM generates responses based on provided input and context.

An AI agent uses an LLM, instructions, tools and execution logic to perform tasks.

**AI Agent = LLM + Instructions + Tools + Context + Runtime**

The LLM decides which action to take, while the runtime executes the action.

## 3. Core ADK Components

| Component | Responsibility |
|---|---|
| Agent | Defines agent behaviour and capabilities |
| Runner | Manages agent execution |
| Model | Performs LLM reasoning and generation |
| Tools | Execute external operations |
| Session | Stores conversation history and state |
| State | Stores structured application information |
| Memory | Supports information retrieval across conversations |
| Events | Represent agent execution activities |
| Artifacts | Manage files and binary data |
| Callbacks | Intercept execution for validation, logging and control |

## 4. Types of Agents

| Agent | Purpose |
|---|---|
| LlmAgent | LLM-driven decision-making |
| SequentialAgent | Executes agents in a fixed sequence |
| ParallelAgent | Executes agents concurrently |
| LoopAgent | Repeated execution until a stopping condition |
| Custom Agent | Developer-defined orchestration logic |

`Agent` is an alias for `LlmAgent` in ADK Python.

Workflow agents do not require an LLM for their orchestration logic.

Newer ADK versions also support graph-based workflows.

## 5. Agent Execution Lifecycle

1. User sends a message.
2. Runner loads the corresponding session.
3. Agent prepares the model request using instructions, history and tool schemas.
4. LLM generates a response or requests a tool call.
5. ADK executes the requested tool.
6. Tool result is returned to the LLM.
7. Model and tool execution may repeat until completion.
8. Execution events and applicable state updates are recorded.
9. Application consumes the final response.

The LLM does not execute Python functions directly.

## 6. Important Agent Parameters

| Parameter | Purpose |
|---|---|
| `name` | Unique agent identifier |
| `model` | LLM used by the agent |
| `description` | Explains agent capabilities |
| `instruction` | Defines agent behaviour and rules |
| `tools` | Available external capabilities |
| `sub_agents` | Child agents for delegation or orchestration |
| `output_key` | Stores agent output in session state |
| `generate_content_config` | Configures model generation parameters |

**Description vs Instruction:**

- Description: What the agent does.
- Instruction: How the agent should behave.

## 7. Basic Agent Implementation

```python
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent

load_dotenv(Path(__file__).with_name(".env"))


def get_leave_policy() -> dict:
    """Return company leave policy."""
    return {
        "annual_leave": 20,
        "sick_leave": 10
    }


root_agent = Agent(
    name="hr_assistant",
    model=os.environ["GEMINI_MODEL"],
    description="Handles HR-related questions.",
    instruction="""
    You are an HR assistant.
    Use tools to retrieve company policies.
    Never invent company information.
    """,
    tools=[get_leave_policy]
)
```

`root_agent` is the conventional entry point for ADK CLI and Web UI discovery.

## 8. Runner and Session

- Creating an Agent object does not execute the agent.
- Runner is responsible for managing execution.
- `runner.run_async()` returns an asynchronous stream of events.
- `event.is_final_response()` identifies final response events.
- Sessions are identified using application, user and session IDs.
- `InMemorySessionService` does not persist data after process termination.

## 9. ADK vs LangGraph

| LangGraph / LangChain | Google ADK |
|---|---|
| Agent / create_agent | LlmAgent |
| StateGraph | Graph workflows |
| Graph state | Session state |
| Checkpointer | Session service (conceptually) |
| ToolNode / @tool | FunctionTool / Python function |
| invoke / astream | Runner / run_async |
| Middleware | Callbacks and plugins |
| Supervisor | Root agent and sub-agents |

These are conceptual similarities, not exact equivalents.

## 10. Setup and Useful Commands

Installation:

```bash
uv init --python 3.12 adk-learning
uv add google-adk python-dotenv
```

Create an agent:

```bash
uv run adk create hr_assistant
```

Run using terminal:

```bash
uv run adk run hr_assistant
```

Run development UI:

```bash
uv run adk web
```

Web UI: http://localhost:8000

Environment variables:

```env
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your_api_key
GEMINI_MODEL=your_free_tier_model
```

## 11. Important Engineering Takeaways

- Agent defines behaviour; Runner manages execution.
- LLM reasoning and deterministic orchestration are different.
- A single user request may trigger multiple LLM calls.
- Temperature zero does not guarantee deterministic output.
- Agent instructions are not a security boundary.
- Authorization and validation must be enforced in application code.
- Multiple agents are not always better than a single agent.
- Never commit API keys or `.env` files.
- Keep workflows bounded to conserve API quota.
- Use synthetic data when experimenting with free-tier APIs.

## 12. References

- Documentation: https://adk.dev/
- Source code: https://github.com/google/adk-python
- Examples: https://github.com/google/adk-samples
- Gemini pricing: https://ai.google.dev/gemini-api/docs/pricing

