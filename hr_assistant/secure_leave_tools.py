
import asyncio

from uuid import uuid4

from google.adk.tools import ToolContext

from pydantic import ValidationError

from .security import Principal

from .leave_service import leave_service


def create_leave_tools(
    principal: Principal
):

    async def get_secure_leave_balance() -> dict:
        """Get the authenticated employee's leave balance."""

        balance = await asyncio.to_thread(

            leave_service.get_balance,

            principal
        )

        return {
            "employee_id": principal.employee_id,
            "balance": balance
        }

    async def submit_secure_leave(
        days: int,

        reason: str,

        tool_context: ToolContext
    ) -> dict:
        """
        Submit a leave request for the authenticated
        employee after confirmation.
        """

        if type(days) is not int or not 1 <= days <= 30:

            return {
                "status": "error",
                "code": "INVALID_LEAVE_DAYS"
            }

        if not isinstance(reason, str):

            return {
                "status": "error",
                "code": "INVALID_REASON"
            }

        reason = reason.strip()

        if not 3 <= len(reason) <= 300:

            return {
                "status": "error",
                "code": "INVALID_REASON"
            }

        confirmation = (
            tool_context.tool_confirmation
        )

        if confirmation is None:

            request_id = str(uuid4())

            tool_context.request_confirmation(

                hint=(
                    f"Submit {days} leave days "
                    f"for employee "
                    f"{principal.employee_id}?"
                ),

                payload={
                    "request_id": request_id,
                    "employee_id": principal.employee_id,
                    "days": days,
                    "reason": reason
                }
            )

            return {
                "status": "confirmation_required"
            }

        if not confirmation.confirmed:

            return {
                "status": "cancelled"
            }

        payload = confirmation.payload

        if not isinstance(payload, dict):

            return {
                "status": "error",
                "code": "INVALID_CONFIRMATION"
            }

        request_id = payload.get("request_id")

        if (

            payload.get("employee_id")
            != principal.employee_id

            or payload.get("days") != days

            or payload.get("reason") != reason

            or not isinstance(request_id, str)

            or not request_id

        ):

            return {
                "status": "error",
                "code": "CONFIRMATION_MISMATCH"
            }

        try:

            return await asyncio.to_thread(

                leave_service.submit_request,

                principal,

                principal.employee_id,

                days,

                reason,

                request_id
            )

        except PermissionError:

            return {
                "status": "error",
                "code": "ACCESS_DENIED"
            }

        except (ValueError, ValidationError):

            return {
                "status": "error",
                "code": "INVALID_LEAVE_REQUEST"
            }

    return [

        get_secure_leave_balance,

        submit_secure_leave
    ]
