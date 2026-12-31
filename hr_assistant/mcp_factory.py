
import sys

from pathlib import Path

from mcp import StdioServerParameters

from google.adk.tools.mcp_tool import (
    McpToolset,
    StdioConnectionParams,
)

from .security import PRINCIPALS


PROJECT_ROOT = (
    Path(__file__).resolve().parents[1]
)


def create_hr_toolset(
    user_id: str,
    allowed_tools: list[str],
) -> McpToolset:

    if user_id not in PRINCIPALS:

        raise PermissionError(
            "Invalid trusted identity"
        )

    if not allowed_tools:

        raise ValueError(
            "At least one tool is required"
        )

    params = StdioServerParameters(

        command=sys.executable,

        args=[
            "-m",
            "mcp_servers.hr_server",
        ],

        cwd=str(PROJECT_ROOT),

        env={
            "HR_DEMO_USER_ID": user_id,
        },
    )

    return McpToolset(

        connection_params=StdioConnectionParams(
            server_params=params,
            timeout=30,
        ),

        tool_filter=allowed_tools,
    )
