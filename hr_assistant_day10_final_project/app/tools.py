from __future__ import annotations

from typing import Any

from google.adk import Context
from google.genai import types
from pydantic import BaseModel

from app import database


class LeaveRequestToolResult(BaseModel):
    request_id: int | None = None
    status: str | None = None
    leave_type: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    days: int | None = None
    message: str | None = None
    error: str | None = None


def get_my_profile(context: Context) -> dict[str, Any]:
    """Return the authenticated employee's own profile. Never accepts an employee ID from the model."""
    profile = database.get_employee(context.user_id)
    return profile or {"error": "Employee profile not found."}


def get_my_leave_balance(context: Context) -> dict[str, Any]:
    """Return the authenticated employee's own annual and sick leave balances."""
    balance = database.get_leave_balance(context.user_id)
    return balance or {"error": "Leave balance not found."}


def submit_leave_request(
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str,
    context: Context,
) -> LeaveRequestToolResult:
    """Submit a leave request for the authenticated employee. It is PENDING until a manager approves it."""
    try:
        request = database.create_leave_request(
            employee_id=context.user_id,
            leave_type=leave_type.lower(),
            start_date=start_date,
            end_date=end_date,
            reason=reason,
        )
        # Do not deduct leave balance here. The manager decision transaction
        # deducts it only after approval.
        context.state["user:last_leave_request_id"] = request["request_id"]
        context.state["last_leave_request_status"] = "PENDING"
        return LeaveRequestToolResult(
            request_id=request["request_id"],
            status=request["status"],
            leave_type=request["leave_type"],
            start_date=request["start_date"],
            end_date=request["end_date"],
            days=request["days"],
            message="Request submitted. It is pending manager approval.",
        )
    except ValueError as exc:
        return LeaveRequestToolResult(error=str(exc))


def get_my_leave_requests(context: Context) -> list[dict[str, Any]]:
    """List leave requests belonging only to the authenticated employee."""
    return database.list_employee_leave_requests(context.user_id)


async def search_past_conversations(
    query: str,
    context: Context,
) -> dict[str, Any]:
    """Search this authenticated user's previous HR assistant conversations."""
    result = await context.search_memory(query)
    memories = []
    for item in result.memories:
        text = " ".join(
            part.text for part in (item.content.parts or []) if part.text
        )
        memories.append({"author": item.author, "text": text[:1200]})
    return {"matches": memories}


async def save_my_leave_summary(context: Context) -> dict[str, Any]:
    """Save a text summary of the authenticated employee's leave information as an ADK artifact."""
    profile = database.get_employee(context.user_id)
    balance = database.get_leave_balance(context.user_id)
    requests = database.list_employee_leave_requests(context.user_id)

    summary = [
        f"Leave summary for: {profile['full_name'] if profile else context.user_id}",
        f"Department: {profile['department'] if profile else 'Unknown'}",
        f"Annual leave remaining: {balance['annual_remaining'] if balance else 'Unknown'}",
        f"Sick leave remaining: {balance['sick_remaining'] if balance else 'Unknown'}",
        "",
        "Recent requests:",
    ]
    for item in requests:
        summary.append(
            f"#{item['request_id']} {item['leave_type']} {item['start_date']}.."
            f"{item['end_date']} ({item['days']} days): {item['status']}"
        )
    if not requests:
        summary.append("No leave requests found.")

    version = await context.save_artifact(
        filename="my_leave_summary.txt",
        artifact=types.Part.from_text(text="\n".join(summary)),
    )
    return {"artifact": "my_leave_summary.txt", "version": version}
