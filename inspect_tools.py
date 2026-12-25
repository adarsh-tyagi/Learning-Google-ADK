import inspect
from typing import get_type_hints


def get_employee_details(employee_id: str) -> dict:
    """Retrieve employee information using employee ID."""

    return {
        "employee_id": employee_id,
        "name": "Rahul"
    }
    

print("Function name")
print(get_employee_details.__name__)

print("\nDocstring")
print(inspect.getdoc(get_employee_details))

print("\nSignature")
print(inspect.signature(get_employee_details))

print("\nType Hints")
print(get_type_hints(get_employee_details))

