import re

from google.adk.tools import BaseTool, ToolContext


EMPLOYEE_ID_PATTERN = re.compile(
    r"^[0-9]{1,10}$"
)


def before_tool(
    tool: BaseTool,

    args: dict,

    tool_context: ToolContext
):

    employee_id = args.get("employee_id")

    if employee_id is not None:

        if not isinstance(employee_id, str):

            return {
                "status": "error",
                "code": "INVALID_EMPLOYEE_ID"
            }

        if not EMPLOYEE_ID_PATTERN.fullmatch(
            employee_id
        ):

            return {
                "status": "error",
                "code": "INVALID_EMPLOYEE_ID"
            }

    return None