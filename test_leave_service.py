
import sqlite3

from contextlib import closing

import pytest

from hr_assistant.security import PRINCIPALS

from hr_assistant.leave_service import LeaveService


@pytest.fixture
def service(tmp_path):

    db_path = tmp_path / "test_leave.db"

    with closing(
        sqlite3.connect(db_path)
    ) as conn:

        conn.executescript("""
            CREATE TABLE leave_balances (
                employee_id TEXT PRIMARY KEY,
                balance INTEGER NOT NULL
                    CHECK (balance >= 0)
            );

            CREATE TABLE leave_requests (
                request_id TEXT PRIMARY KEY,
                requested_by TEXT NOT NULL,
                employee_id TEXT NOT NULL,
                days INTEGER NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL,
                approved_by TEXT
            );

            CREATE TABLE audit_logs (
                id INTEGER PRIMARY KEY,
                request_id TEXT,
                actor TEXT,
                action TEXT
            );

            INSERT INTO leave_balances
            VALUES ('101', 12);

            INSERT INTO leave_balances
            VALUES ('102', 8);
        """)

        conn.commit()

    return LeaveService(db_path)


def test_submit_without_deduction(service):

    employee = PRINCIPALS["user_101"]

    result = service.submit_request(
        employee,
        "101",
        3,
        "Personal reasons"
    )

    assert result["status"] == "pending"

    assert service.get_balance(employee) == 12


def test_unauthorized_employee(service):

    employee = PRINCIPALS["user_101"]

    with pytest.raises(PermissionError):

        service.submit_request(
            employee,
            "102",
            3,
            "Personal reasons"
        )


def test_employee_cannot_approve(service):

    employee = PRINCIPALS["user_101"]

    request = service.submit_request(
        employee,
        "101",
        3,
        "Personal reasons"
    )

    with pytest.raises(PermissionError):

        service.decide_request(
            employee,
            request["request_id"],
            True
        )

    assert service.get_balance(employee) == 12


def test_idempotent_approval(service):

    employee = PRINCIPALS["user_101"]

    admin = PRINCIPALS["hr_admin"]

    request = service.submit_request(
        employee,
        "101",
        3,
        "Personal reasons"
    )

    request_id = request["request_id"]

    first = service.decide_request(
        admin,
        request_id,
        True
    )

    second = service.decide_request(
        admin,
        request_id,
        True
    )

    assert first["status"] == "approved"

    assert second["already_processed"] is True

    assert service.get_balance(employee) == 9


def test_recheck_balance(service):

    employee = PRINCIPALS["user_101"]

    admin = PRINCIPALS["hr_admin"]

    first = service.submit_request(
        employee,
        "101",
        7,
        "Personal reasons"
    )

    second = service.submit_request(
        employee,
        "101",
        7,
        "Family reasons"
    )

    service.decide_request(
        admin,
        first["request_id"],
        True
    )

    with pytest.raises(ValueError):

        service.decide_request(
            admin,
            second["request_id"],
            True
        )

    assert service.get_balance(employee) == 5


def test_rejection_preserves_balance(service):

    employee = PRINCIPALS["user_101"]

    admin = PRINCIPALS["hr_admin"]

    request = service.submit_request(
        employee,
        "101",
        3,
        "Personal reasons"
    )

    result = service.decide_request(
        admin,
        request["request_id"],
        False
    )

    assert result["status"] == "rejected"

    assert service.get_balance(employee) == 12


def test_idempotent_submission(service):

    employee = PRINCIPALS["user_101"]

    first = service.submit_request(
        employee,
        "101",
        3,
        "Personal reasons",
        request_id="request-001"
    )

    second = service.submit_request(
        employee,
        "101",
        3,
        "Personal reasons",
        request_id="request-001"
    )

    assert first == second

    assert service.get_balance(employee) == 12
