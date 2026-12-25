import asyncio

from hr_assistant.tools import (
    get_employee_details,
    get_leave_balance,
    get_department_employees,
    get_department_leave_summary
)


async def main():

    print(await get_employee_details("101"))

    print(await get_leave_balance("103"))

    print(await get_employee_details("999"))

    print(
        await get_department_employees("Engineering")
    )
    
    print(await get_department_leave_summary("Engineering"))


if __name__ == "__main__":
    asyncio.run(main())