from pydantic import BaseModel, Field


class EmployeeSearch(BaseModel):
    department: str
    minimum_leave_balance: int = Field(default=0, ge=0)
    

class EmployeeResponse(BaseModel):
    employee_id: str
    name: str
    department: str
    leave_balance: int
    
    