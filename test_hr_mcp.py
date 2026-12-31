
import asyncio
import sys

from pathlib import Path

from mcp import Client, StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parent


async def test_identity(user_id: str):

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

    async with Client(params) as client:

        print("\nTesting identity:", user_id)

        discovered = await client.list_tools()

        print(
            "Available tools:",
            [tool.name for tool in discovered.tools],
        )

        async def call(name, arguments):

            result = await client.call_tool(
                name,
                arguments=arguments,
            )

            assert not result.is_error

            data = result.structured_content

            assert isinstance(data, dict)

            return data

        own_profile = await call(
            "get_employee_profile",
            {"employee_id": "101"},
        )

        other_profile = await call(
            "get_employee_profile",
            {"employee_id": "102"},
        )

        department = await call(
            "get_department_profiles",
            {"department": "Engineering"},
        )

        print("\nEmployee 101:", own_profile)
        print("Employee 102:", other_profile)
        print("Department:", department)

        if user_id == "user_101":

            assert own_profile["status"] == "success"

            assert (
                other_profile["code"]
                == "ACCESS_DENIED"
            )

            assert (
                department["code"]
                == "ACCESS_DENIED"
            )

            balance = await call(
                "get_my_leave_balance",
                {},
            )

            assert balance["status"] == "success"

            print("Leave balance:", balance)

        elif user_id == "hr_admin":

            assert own_profile["status"] == "success"

            assert other_profile["status"] == "success"

            assert department["status"] == "success"

        policy = await call(
            "get_leave_policy",
            {},
        )

        assert policy["annual_leave_days"] == 20

        print("\nIdentity tests passed")


async def main():

    await test_identity("user_101")

    await test_identity("hr_admin")

    print("\nAll MCP authorization tests passed")


if __name__ == "__main__":

    asyncio.run(main())
