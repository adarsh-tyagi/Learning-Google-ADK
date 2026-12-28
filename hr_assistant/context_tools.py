
from typing import Literal

from google.adk.tools import ToolContext


def set_response_preference(
    style: Literal["concise", "detailed"],
    tool_context: ToolContext
) -> dict:
    """Save the user's preferred response style."""

    if style not in {"concise", "detailed"}:

        return {
            "status": "error",
            "message": "Unsupported response style."
        }

    tool_context.state["user:response_style"] = style

    return {
        "status": "success",
        "response_style": style
    }


def get_response_preference(
    tool_context: ToolContext
) -> dict:
    """Retrieve the user's saved response preference."""

    style = tool_context.state.get(
        "user:response_style",
        "concise"
    )

    return {
        "status": "success",
        "response_style": style
    }


def get_company_configuration(
    tool_context: ToolContext
) -> dict:
    """Retrieve shared company configuration."""

    return {
        "company_name": tool_context.state.get(
            "app:company_name",
            "DemoCorp"
        )
    }
