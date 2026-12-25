import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "employees.db"

DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

EMPLOYEES = [
    ("101", "Rahul", "Engineering", 12),
    ("102", "Amit", "Finance", 8),
    ("103", "Priya", "Engineering", 15),
    ("104", "Neha", "HR", 10),
    ("105", "Rohit", "Engineering", 6)
]

def initialize_database():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                leave_balance INTEGER NOT NULL
                    CHECK (leave_balance >= 0)
            )
        """)

        connection.executemany("""
            INSERT OR IGNORE INTO employees (
                employee_id,
                name,
                department,
                leave_balance
            )
            VALUES (?, ?, ?, ?)
        """, EMPLOYEES)

        connection.commit()

    print(f"Database initialized: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()