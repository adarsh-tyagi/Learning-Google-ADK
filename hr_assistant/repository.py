from pathlib import Path

import aiosqlite


DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "employees.db"
)


class EmployeeRepository:

    async def get_by_id(
        self,
        employee_id: str
    ) -> dict | None:

        async with aiosqlite.connect(DB_PATH) as db:

            db.row_factory = aiosqlite.Row

            async with db.execute(
                """
                SELECT
                    employee_id,
                    name,
                    department,
                    leave_balance
                FROM employees
                WHERE employee_id = ?
                """,
                (employee_id,)
            ) as cursor:

                employee = await cursor.fetchone()

                return dict(employee) if employee else None

    async def get_by_department(
        self,
        department: str
    ) -> list[dict]:

        async with aiosqlite.connect(DB_PATH) as db:

            db.row_factory = aiosqlite.Row

            async with db.execute(
                """
                SELECT
                    employee_id,
                    name,
                    department,
                    leave_balance
                FROM employees
                WHERE department = ? COLLATE NOCASE
                ORDER BY employee_id
                LIMIT 100
                """,
                (department,)
            ) as cursor:

                employees = await cursor.fetchall()

                return [
                    dict(employee)
                    for employee in employees
                ]
                
    
    async def department_leave_summary(self, department: str) -> dict:
        async with aiosqlite.connect(DB_PATH) as db:
        
            db.row_factory = aiosqlite.Row

            async with db.execute(
                """
                SELECT
                    count(*) as total_employee,
                    sum(leave_balance) as total_remaining_leaves,
                    avg(leave_balance) as average_remaining_leaves
                FROM employees
                WHERE department = ? COLLATE NOCASE
                """,
                (department,)
            ) as cursor:

                summary = await cursor.fetchone()

                return dict(summary) if summary else None


employee_repository = EmployeeRepository()