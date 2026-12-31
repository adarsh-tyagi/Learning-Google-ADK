
import sqlite3
import uuid

from pathlib import Path
from contextlib import closing

from pydantic import BaseModel, Field

from .security import (
    Principal,
    can_request_leave,
    can_approve_leave
)


DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "leave_demo.db"
)


class LeaveRequest(BaseModel):

    employee_id: str = Field(
        pattern=r"^[0-9]{1,10}$"
    )

    days: int = Field(
        ge=1,
        le=30,
        strict=True
    )

    reason: str = Field(
        min_length=3,
        max_length=300
    )


class LeaveService:

    def __init__(self, db_path=DB_PATH):

        self.db_path = db_path

    def connect(self):

        conn = sqlite3.connect(
            self.db_path,
            timeout=10
        )

        conn.row_factory = sqlite3.Row

        conn.execute(
            "PRAGMA foreign_keys = ON"
        )

        return conn

    def submit_request(
        self,

        principal: Principal,

        employee_id: str,

        days: int,

        reason: str,

        request_id: str | None = None
    ) -> dict:

        request = LeaveRequest(
            employee_id=employee_id,
            days=days,
            reason=reason
        )

        if not can_request_leave(
            principal,
            request.employee_id
        ):

            raise PermissionError(
                "Cannot request leave for another employee."
            )

        request_id = (
            request_id or str(uuid.uuid4())
        )

        with closing(self.connect()) as conn:

            with conn:

                conn.execute("BEGIN IMMEDIATE")

                existing = conn.execute("""
                    SELECT *
                    FROM leave_requests
                    WHERE request_id = ?
                """, (request_id,)).fetchone()

                if existing:

                    if (
                        existing["requested_by"]
                        != principal.user_id

                        or existing["employee_id"]
                        != request.employee_id

                        or existing["days"]
                        != request.days

                        or existing["reason"]
                        != request.reason
                    ):

                        raise ValueError(
                            "Request ID conflict."
                        )

                    return {
                        "request_id": request_id,
                        "status": existing["status"]
                    }

                employee = conn.execute("""
                    SELECT balance
                    FROM leave_balances
                    WHERE employee_id = ?
                """, (
                    request.employee_id,
                )).fetchone()

                if employee is None:

                    raise ValueError(
                        "Employee not found."
                    )

                if employee["balance"] < request.days:

                    raise ValueError(
                        "Insufficient leave balance."
                    )

                conn.execute("""
                    INSERT INTO leave_requests (
                        request_id,
                        requested_by,
                        employee_id,
                        days,
                        reason,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, 'pending')
                """, (

                    request_id,

                    principal.user_id,

                    request.employee_id,

                    request.days,

                    request.reason
                ))

                conn.execute("""
                    INSERT INTO audit_logs (
                        request_id,
                        actor,
                        action
                    )
                    VALUES (?, ?, ?)
                """, (

                    request_id,

                    principal.user_id,

                    "LEAVE_REQUEST_SUBMITTED"
                ))

        return {

            "request_id": request_id,

            "status": "pending"
        }

    def decide_request(
        self,

        principal: Principal,

        request_id: str,

        approve: bool
    ) -> dict:

        if not can_approve_leave(principal):

            raise PermissionError(
                "HR administrator permission required."
            )

        if type(approve) is not bool:

            raise ValueError(
                "Approval decision must be boolean."
            )

        with closing(self.connect()) as conn:

            with conn:

                conn.execute("BEGIN IMMEDIATE")

                request = conn.execute("""
                    SELECT *
                    FROM leave_requests
                    WHERE request_id = ?
                """, (request_id,)).fetchone()

                if request is None:

                    raise ValueError(
                        "Leave request not found."
                    )

                if (
                    request["requested_by"]
                    == principal.user_id

                    or request["employee_id"]
                    == principal.employee_id
                ):

                    raise PermissionError(
                        "Self-approval is not permitted."
                    )

                target_status = (
                    "approved"
                    if approve
                    else "rejected"
                )

                if request["status"] == target_status:

                    return {
                        "request_id": request_id,
                        "status": target_status,
                        "already_processed": True
                    }

                if request["status"] != "pending":

                    raise ValueError(
                        "Request has already been decided."
                    )

                if approve:

                    updated = conn.execute("""
                        UPDATE leave_balances

                        SET balance = balance - ?

                        WHERE employee_id = ?

                        AND balance >= ?
                    """, (

                        request["days"],

                        request["employee_id"],

                        request["days"]
                    ))

                    if updated.rowcount != 1:

                        raise ValueError(
                            "Insufficient current balance."
                        )

                conn.execute("""
                    UPDATE leave_requests

                    SET status = ?,

                        approved_by = ?

                    WHERE request_id = ?
                """, (

                    target_status,

                    principal.user_id,

                    request_id
                ))

                conn.execute("""
                    INSERT INTO audit_logs (
                        request_id,
                        actor,
                        action
                    )
                    VALUES (?, ?, ?)
                """, (

                    request_id,

                    principal.user_id,

                    f"LEAVE_{target_status.upper()}"
                ))

        return {

            "request_id": request_id,

            "status": target_status,

            "already_processed": False
        }

    def get_balance(
        self,
        principal: Principal
    ) -> int:

        with closing(self.connect()) as conn:

            row = conn.execute("""
                SELECT balance

                FROM leave_balances

                WHERE employee_id = ?
            """, (

                principal.employee_id,
            )).fetchone()

        if row is None:

            raise ValueError(
                "Employee not found."
            )

        return row["balance"]


leave_service = LeaveService()
