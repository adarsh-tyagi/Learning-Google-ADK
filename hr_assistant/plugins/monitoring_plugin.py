
from google.adk.plugins.base_plugin import BasePlugin

from google.adk.agents.callback_context import (
    CallbackContext,
)

from google.adk.models import LlmResponse

from hr_assistant.observability import (
    log_event,
)


class MonitoringPlugin(BasePlugin):

    def __init__(self):

        super().__init__(
            name="hr_monitoring"
        )

    async def before_model_callback(
        self,
        *,
        callback_context,
        llm_request,
    ):

        log_event(

            "model_request_started",

            invocation_id=(
                callback_context.invocation_id
            ),

            agent=callback_context.agent_name,
        )

        return None

    async def after_model_callback(
        self,
        *,
        callback_context: CallbackContext,
        llm_response: LlmResponse,
    ):

        usage = llm_response.usage_metadata

        if usage:

            log_event(

                "model_usage",

                invocation_id=(
                    callback_context.invocation_id
                ),

                agent=callback_context.agent_name,

                input_tokens=(
                    usage.prompt_token_count
                ),

                output_tokens=(
                    usage.candidates_token_count
                ),

                total_tokens=(
                    usage.total_token_count
                ),
            )

        return None

    async def before_tool_callback(
        self,
        *,
        tool,
        tool_args,
        tool_context,
    ):

        log_event(

            "tool_requested",

            tool=tool.name,

            invocation_id=(
                tool_context.invocation_id
            ),
        )

        return None

    async def after_tool_callback(
        self,
        *,
        tool,
        tool_args,
        tool_context,
        result,
    ):

        log_event(

            "tool_returned",

            tool=tool.name,

            invocation_id=(
                tool_context.invocation_id
            ),
        )

        return None
