
from pydantic import BaseModel, Field


class EmployeeRecord(BaseModel):

    employee_id: str

    name: str

    department: str

    leave_balance: int = Field(ge=0)


class DepartmentReport(BaseModel):

    department: str

    employees: list[EmployeeRecord]

    total_employees: int = Field(ge=0)

    total_remaining_leaves: int = Field(ge=0)

    average_remaining_leaves: float = Field(ge=0)


class NarrativeSummary(BaseModel):

    summary: str = Field(
        description=(
            "A concise qualitative summary "
            "of the supplied department report."
        )
    )
