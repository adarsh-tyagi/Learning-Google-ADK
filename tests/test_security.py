import pytest

from hr_assistant.security import (
    PRINCIPALS,
    can_read_employee,
    can_request_leave,
    can_approve_leave,
)


@pytest.mark.parametrize(
    "user_id,target,expected",
    [
        ("user_101", "101", True),
        ("user_101", "102", False),
        ("user_102", "101", False),
        ("hr_admin", "101", True),
    ],
)
def test_employee_access(
    user_id,
    target,
    expected,
):

    principal = PRINCIPALS[user_id]

    assert (
        can_read_employee(principal, target)
        == expected
    )


def test_employee_cannot_approve():

    assert not can_approve_leave(
        PRINCIPALS["user_101"]
    )


def test_admin_can_approve():

    assert can_approve_leave(
        PRINCIPALS["hr_admin"]
    )


def test_cross_employee_leave_denied():

    assert not can_request_leave(
        PRINCIPALS["user_101"],
        "102",
    )