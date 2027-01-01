from datetime import date, timedelta

from app import database


def test_employee_isolation_and_leave_approval(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    employee_101 = database.get_employee("101")
    employee_102 = database.get_employee("102")
    assert employee_101["full_name"] == "Rahul Sharma"
    assert employee_102["full_name"] == "Amit Verma"

    before = database.get_leave_balance("101")["annual_remaining"]
    start = date.today() + timedelta(days=10)
    end = start + timedelta(days=2)
    request = database.create_leave_request(
        employee_id="101",
        leave_type="annual",
        start_date=start.isoformat(),
        end_date=end.isoformat(),
        reason="Family event",
    )
    assert request["status"] == "PENDING"
    assert database.get_leave_balance("101")["annual_remaining"] == before

    approved = database.decide_leave_request(
        request_id=request["request_id"],
        manager_id="manager",
        decision="approved",
        comment="Approved",
    )
    assert approved["status"] == "APPROVED"
    assert database.get_leave_balance("101")["annual_remaining"] == before - 3

    assert database.list_employee_leave_requests("102") == []


def test_rejection_does_not_deduct_balance(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    before = database.get_leave_balance("102")["sick_remaining"]
    start = date.today() + timedelta(days=10)
    request = database.create_leave_request(
        employee_id="102",
        leave_type="sick",
        start_date=start.isoformat(),
        end_date=start.isoformat(),
        reason="Medical appointment",
    )
    rejected = database.decide_leave_request(
        request_id=request["request_id"],
        manager_id="manager",
        decision="rejected",
        comment="Insufficient documentation",
    )
    assert rejected["status"] == "REJECTED"
    assert database.get_leave_balance("102")["sick_remaining"] == before
