
from pathlib import Path

from google.adk.sessions import DatabaseSessionService


DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
)

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

SESSION_DB_PATH = DATA_DIR / "sessions.db"

SESSION_DB_URL = (
    f"sqlite+aiosqlite:///"
    f"{SESSION_DB_PATH.as_posix()}"
)


def create_session_service():

    return DatabaseSessionService(
        db_url=SESSION_DB_URL
    )
