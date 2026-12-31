
from dataclasses import dataclass
from typing import Literal


Role = Literal[
    "employee",
    "hr_admin"
]


@dataclass(frozen=True)
class Principal:

    user_id: str

    employee_id: str

    role: Role


# Fictional trusted identity directory.
# In production, use authenticated backend identity.

PRINCIPALS = {

    "user_101": Principal(
        user_id="user_101",
        employee_id="101",
        role="employee"
    ),

    "user_102": Principal(
        user_id="user_102",
        employee_id="102",
        role="employee"
    ),

    "hr_admin": Principal(
        user_id="hr_admin",
        employee_id="900",
        role="hr_admin"
    )
}


def can_read_employee(
    principal: Principal,
    employee_id: str
) -> bool:

    if principal.role == "hr_admin":
        return True

    return (
        principal.employee_id == employee_id
    )


def can_request_leave(
    principal: Principal,
    employee_id: str
) -> bool:

    return (
        principal.employee_id == employee_id
    )


def can_approve_leave(
    principal: Principal
) -> bool:

    return principal.role == "hr_admin"
