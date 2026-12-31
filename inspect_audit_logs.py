from contextlib import closing

from hr_assistant.leave_service import (
    leave_service
)


with closing(leave_service.connect()) as conn:

    rows = conn.execute("""
        SELECT
            request_id,
            actor,
            action,
            created_at

        FROM audit_logs

        ORDER BY id DESC
    """).fetchall()

    for row in rows:

        print(dict(row))