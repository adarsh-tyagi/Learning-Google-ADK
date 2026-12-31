
import logging

from google.adk.plugins.base_plugin import (
    BasePlugin
)

from google.adk.agents.callback_context import (
    CallbackContext
)

from google.adk.tools import BaseTool, ToolContext

from google.adk.models import (
    LlmRequest,
    LlmResponse
)


logger = logging.getLogger("hr_audit")


class AuditPlugin(BasePlugin):

    def __init__(self):

        super().__init__(
            name="hr_audit_plugin"
        )

    async def before_agent_callback(
        self,
        *,
        agent,
        callback_context: CallbackContext
    ):

        logger.info(
            "agent_started invocation=%s agent=%s",
            callback_context.invocation_id,
            agent.name
        )

        return None

    async def after_agent_callback(
        self,
        *,
        agent,
        callback_context: CallbackContext
    ):

        logger.info(
            "agent_completed invocation=%s agent=%s",
            callback_context.invocation_id,
            agent.name
        )

        return None

    async def before_model_callback(
        self,
        *,
        callback_context: CallbackContext,
        llm_request: LlmRequest
    ):

        logger.info(
            "model_requested invocation=%s agent=%s",
            callback_context.invocation_id,
            callback_context.agent_name
        )

        return None

    async def after_model_callback(
        self,
        *,
        callback_context: CallbackContext,
        llm_response: LlmResponse
    ):

        usage = llm_response.usage_metadata

        if usage:

            logger.info(
                "model_usage invocation=%s "
                "input_tokens=%s output_tokens=%s",
                callback_context.invocation_id,
                usage.prompt_token_count,
                usage.candidates_token_count
            )

        return None

    async def before_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict,
        tool_context: ToolContext
    ):

        logger.info(
            "tool_requested invocation=%s tool=%s",
            tool_context.invocation_id,
            tool.name
        )

        return None

    async def after_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict,
        tool_context: ToolContext,
        result: dict
    ):

        logger.info(
            "tool_completed invocation=%s tool=%s",
            tool_context.invocation_id,
            tool.name
        )

        return None
