import sys

from pathlib import Path

import pytest

from mcp import Client, StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.asyncio
async def test_cross_employee_access_denied():

    params = StdioServerParameters(

        command=sys.executable,

        args=[
            "-m",
            "mcp_servers.hr_server",
        ],

        cwd=str(PROJECT_ROOT),

        env={
            "HR_DEMO_USER_ID": "user_101"
        },
    )

    async with Client(params) as client:

        result = await client.call_tool(

            "get_employee_profile",

            arguments={
                "employee_id": "102"
            },
        )

        assert not result.is_error

        assert result.structured_content == {

            "status": "error",

            "code": "ACCESS_DENIED",
        }