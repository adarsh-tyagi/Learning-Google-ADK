from __future__ import annotations

from typing import Any

from google.adk import Context, Workflow
from google.adk.workflow import JoinNode, START

from app import database


def load_profile(node_input: Any, ctx: Context) -> dict[str, Any]:
    """Parallel branch: load only the authenticated user's profile."""
    return database.get_employee(ctx.user_id) or {"error": "Employee not found."}


def load_leave_data(node_input: Any, ctx: Context) -> dict[str, Any]:
    """Parallel branch: load only the authenticated user's balance and requests."""
    return {
        "balance": database.get_leave_balance(ctx.user_id),
        "requests": database.list_employee_leave_requests(ctx.user_id),
    }


def assemble_report(node_input: dict[str, Any]) -> dict[str, Any]:
    """Join node output contains each predecessor result under its node name."""
    return {
        "profile": node_input["load_profile"],
        "balance": node_input["load_leave_data"]["balance"],
        "requests": node_input["load_leave_data"]["requests"],
    }


join = JoinNode(name="join_employee_report")

# START fans out to two deterministic Python nodes. JoinNode waits for both
# branches, then assemble_report combines their results.
report_workflow = Workflow(
    name="employee_report_workflow",
    edges=[(START, (load_profile, load_leave_data), join, assemble_report)],
    max_concurrency=2,
)
