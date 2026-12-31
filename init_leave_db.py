
import sqlite3

from pathlib import Path
from contextlib import closing


DB_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "leave_demo.db"
)


DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)


with closing(sqlite3.connect(DB_PATH)) as conn:

    conn.execute("PRAGMA foreign_keys = ON")

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS leave_balances (

            employee_id TEXT PRIMARY KEY,

            balance INTEGER NOT NULL

                CHECK (balance >= 0)
        );

        CREATE TABLE IF NOT EXISTS leave_requests (

            request_id TEXT PRIMARY KEY,

            requested_by TEXT NOT NULL,

            employee_id TEXT NOT NULL,

            days INTEGER NOT NULL

                CHECK (days BETWEEN 1 AND 30),

            reason TEXT NOT NULL,

            status TEXT NOT NULL

                CHECK (
                    status IN (
                        'pending',
                        'approved',
                        'rejected'
                    )
                ),

            approved_by TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (employee_id)
                REFERENCES leave_balances(employee_id)
        );

        CREATE TABLE IF NOT EXISTS audit_logs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            request_id TEXT NOT NULL,

            actor TEXT NOT NULL,

            action TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)

    conn.executemany("""
        INSERT OR IGNORE INTO leave_balances (
            employee_id,
            balance
        )
        VALUES (?, ?)
    """, [

        ("101", 12),

        ("102", 8),

        ("103", 15)
    ])

    conn.commit()


print("Leave database initialized:", DB_PATH)
