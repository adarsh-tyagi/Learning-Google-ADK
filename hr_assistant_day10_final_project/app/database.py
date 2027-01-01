from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any, Iterator

from app.config import DB_PATH


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    """Yield a short-lived SQLite connection and always close it."""
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connection() as conn:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS employees (
                employee_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                department TEXT NOT NULL,
                title TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS leave_balances (
                employee_id TEXT PRIMARY KEY REFERENCES employees(employee_id),
                annual_remaining INTEGER NOT NULL,
                sick_remaining INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS leave_policies (
                leave_type TEXT PRIMARY KEY,
                entitlement_days INTEGER NOT NULL,
                description TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS public_holidays (
                holiday_date TEXT PRIMARY KEY,
                holiday_name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS leave_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL REFERENCES employees(employee_id),
                leave_type TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                days INTEGER NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('PENDING', 'APPROVED', 'REJECTED')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                decided_at TEXT,
                decided_by TEXT,
                manager_comment TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_leave_requests_employee
            ON leave_requests(employee_id, created_at DESC);

            CREATE INDEX IF NOT EXISTS idx_leave_requests_status
            ON leave_requests(status, created_at DESC);

            CREATE TABLE IF NOT EXISTS audit_logs (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor_id TEXT NOT NULL,
                action TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id TEXT NOT NULL,
                outcome TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        conn.executemany(
            """
            INSERT OR IGNORE INTO employees(employee_id, full_name, department, title)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("101", "Rahul Sharma", "Engineering", "Software Engineer"),
                ("102", "Amit Verma", "Finance", "Financial Analyst"),
            ],
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO leave_balances(employee_id, annual_remaining, sick_remaining)
            VALUES (?, ?, ?)
            """,
            [("101", 12, 5), ("102", 8, 4)],
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO leave_policies(leave_type, entitlement_days, description)
            VALUES (?, ?, ?)
            """,
            [
                ("annual", 20, "Employees receive 20 annual leave days."),
                ("sick", 10, "Employees receive 10 sick leave days."),
            ],
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO public_holidays(holiday_date, holiday_name)
            VALUES (?, ?)
            """,
            [
                ("2027-01-26", "Republic Day"),
                ("2027-08-15", "Independence Day"),
                ("2027-10-02", "Gandhi Jayanti"),
            ],
        )


def get_employee(employee_id: str) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT employee_id, full_name, department, title
            FROM employees WHERE employee_id = ?
            """,
            (employee_id,),
        ).fetchone()
    return dict(row) if row else None


def get_leave_balance(employee_id: str) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT employee_id, annual_remaining, sick_remaining
            FROM leave_balances WHERE employee_id = ?
            """,
            (employee_id,),
        ).fetchone()
    return dict(row) if row else None


def get_leave_policy(leave_type: str) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT leave_type, entitlement_days, description
            FROM leave_policies WHERE leave_type = ?
            """,
            (leave_type.lower(),),
        ).fetchone()
    return dict(row) if row else None


def list_public_holidays(year: int) -> list[dict[str, str]]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT holiday_date, holiday_name
            FROM public_holidays
            WHERE holiday_date >= ? AND holiday_date < ?
            ORDER BY holiday_date
            """,
            (f"{year}-01-01", f"{year + 1}-01-01"),
        ).fetchall()
    return [dict(row) for row in rows]


def create_leave_request(
    employee_id: str,
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str,
) -> dict[str, Any]:
    if leave_type not in {"annual", "sick"}:
        raise ValueError("leave_type must be 'annual' or 'sick'.")

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError as exc:
        raise ValueError("Dates must use YYYY-MM-DD format.") from exc

    if end < start:
        raise ValueError("end_date cannot be earlier than start_date.")
    if start < date.today():
        raise ValueError("Leave cannot start in the past.")
    if not reason.strip():
        raise ValueError("A reason is required.")
    if len(reason) > 500:
        raise ValueError("Reason must be 500 characters or fewer.")

    # This demo counts calendar days. A production implementation should
    # calculate working days using the company's weekend/holiday calendar.
    days = (end - start).days + 1
    balance_column = "annual_remaining" if leave_type == "annual" else "sick_remaining"

    with connection() as conn:
        balance = conn.execute(
            f"SELECT {balance_column} AS remaining FROM leave_balances WHERE employee_id = ?",
            (employee_id,),
        ).fetchone()
        if not balance:
            raise ValueError("Employee leave balance was not found.")
        if days > int(balance["remaining"]):
            raise ValueError("Requested days exceed the available leave balance.")

        cursor = conn.execute(
            """
            INSERT INTO leave_requests(
                employee_id, leave_type, start_date, end_date, days, reason, status
            ) VALUES (?, ?, ?, ?, ?, ?, 'PENDING')
            """,
            (employee_id, leave_type, start_date, end_date, days, reason.strip()),
        )
        request_id = cursor.lastrowid
        conn.execute(
            """
            INSERT INTO audit_logs(actor_id, action, entity_type, entity_id, outcome)
            VALUES (?, 'SUBMIT_LEAVE_REQUEST', 'leave_request', ?, 'PENDING')
            """,
            (employee_id, str(request_id)),
        )
        row = conn.execute(
            "SELECT * FROM leave_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
    return dict(row)


def list_employee_leave_requests(employee_id: str) -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT request_id, leave_type, start_date, end_date, days, status,
                   created_at, decided_at, manager_comment
            FROM leave_requests
            WHERE employee_id = ?
            ORDER BY created_at DESC
            LIMIT 20
            """,
            (employee_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def list_pending_leave_requests() -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT r.request_id, r.employee_id, e.full_name, r.leave_type,
                   r.start_date, r.end_date, r.days, r.reason, r.created_at
            FROM leave_requests r
            JOIN employees e ON e.employee_id = r.employee_id
            WHERE r.status = 'PENDING'
            ORDER BY r.created_at
            """
        ).fetchall()
    return [dict(row) for row in rows]


def decide_leave_request(
    request_id: int,
    manager_id: str,
    decision: str,
    comment: str | None = None,
) -> dict[str, Any]:
    decision = decision.lower()
    if decision not in {"approved", "rejected"}:
        raise ValueError("decision must be approved or rejected.")

    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        request = conn.execute(
            "SELECT * FROM leave_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if not request:
            raise ValueError("Leave request not found.")
        if request["status"] != "PENDING":
            raise ValueError("Only pending requests can be decided.")

        if decision == "approved":
            column = "annual_remaining" if request["leave_type"] == "annual" else "sick_remaining"
            balance = conn.execute(
                f"SELECT {column} AS remaining FROM leave_balances WHERE employee_id = ?",
                (request["employee_id"],),
            ).fetchone()
            if not balance or int(balance["remaining"]) < int(request["days"]):
                raise ValueError("Insufficient balance at approval time.")
            conn.execute(
                f"""
                UPDATE leave_balances
                SET {column} = {column} - ?
                WHERE employee_id = ?
                """,
                (request["days"], request["employee_id"]),
            )
            new_status = "APPROVED"
        else:
            new_status = "REJECTED"

        conn.execute(
            """
            UPDATE leave_requests
            SET status = ?, decided_at = CURRENT_TIMESTAMP,
                decided_by = ?, manager_comment = ?
            WHERE request_id = ?
            """,
            (new_status, manager_id, (comment or "")[:500], request_id),
        )
        conn.execute(
            """
            INSERT INTO audit_logs(actor_id, action, entity_type, entity_id, outcome)
            VALUES (?, ?, 'leave_request', ?, ?)
            """,
            (
                manager_id,
                "APPROVE_LEAVE_REQUEST" if new_status == "APPROVED" else "REJECT_LEAVE_REQUEST",
                str(request_id),
                new_status,
            ),
        )
        result = conn.execute(
            "SELECT * FROM leave_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        conn.commit()
        return dict(result)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at: {DB_PATH}")
