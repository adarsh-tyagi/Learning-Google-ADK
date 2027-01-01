from __future__ import annotations

import logging
from typing import Any

from google.adk.plugins.base_plugin import BasePlugin

from app.observability import safe_user_ref

logger = logging.getLogger("hr_assistant.audit")


class AuditPlugin(BasePlugin):
    """Application-wide, privacy-conscious lifecycle logging and tool guardrails."""

    def __init__(self) -> None:
        super().__init__(name="hr_audit_plugin")

    async def before_agent_callback(
        self,
        *,
        agent: Any,
        callback_context: Any,
    ) -> Any:
        logger.info(
            "event=agent_start user_id=%s agent=%s",
            safe_user_ref(callback_context.user_id),
            agent.name,
        )
        return None

    async def after_agent_callback(
        self,
        *,
        agent: Any,
        callback_context: Any,
    ) -> Any:
        logger.info(
            "event=agent_end user_id=%s agent=%s",
            safe_user_ref(callback_context.user_id),
            agent.name,
        )
        return None

    async def before_model_callback(
        self,
        *,
        callback_context: Any,
        llm_request: Any,
    ) -> Any:
        # Deliberately do not log prompt text or retrieved document contents.
        logger.info(
            "event=model_start user_id=%s agent=%s",
            safe_user_ref(callback_context.user_id),
            callback_context.agent_name,
        )
        return None

    async def before_tool_callback(
        self,
        *,
        tool: Any,
        tool_args: dict[str, Any],
        tool_context: Any,
    ) -> dict[str, Any] | None:
        # Log metadata only. Do not log leave reasons, prompts, API keys or
        # complete tool arguments.
        logger.info(
            "event=tool_start user_id=%s agent=%s tool=%s",
            safe_user_ref(tool_context.user_id),
            tool_context.agent_name,
            tool.name,
        )

        if tool.name == "submit_leave_request":
            if tool_args.get("leave_type") not in {"annual", "sick"}:
                return {"error": "Only annual and sick leave can be submitted."}
            reason = tool_args.get("reason", "")
            if not isinstance(reason, str) or len(reason) > 500:
                return {"error": "Reason must be 500 characters or fewer."}

        return None

    async def after_tool_callback(
        self,
        *,
        tool: Any,
        tool_args: dict[str, Any],
        tool_context: Any,
        result: Any,
    ) -> dict[str, Any] | None:
        logger.info(
            "event=tool_end user_id=%s agent=%s tool=%s",
            safe_user_ref(tool_context.user_id),
            tool_context.agent_name,
            tool.name,
        )
        return None

    async def after_model_callback(
        self,
        *,
        callback_context: Any,
        llm_response: Any,
    ) -> Any:
        usage = getattr(llm_response, "usage_metadata", None)
        if usage:
            logger.info(
                "event=model_usage user_id=%s agent=%s input_tokens=%s output_tokens=%s",
                safe_user_ref(callback_context.user_id),
                callback_context.agent_name,
                getattr(usage, "prompt_token_count", None),
                getattr(usage, "candidates_token_count", None),
            )
        return None

    async def on_event_callback(
        self,
        *,
        invocation_context: Any,
        event: Any,
    ) -> Any:
        logger.info(
            "event=adk_event user_id=%s author=%s",
            safe_user_ref(invocation_context.user_id),
            event.author,
        )
        return None
