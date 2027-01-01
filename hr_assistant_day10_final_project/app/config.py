from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

APP_NAME = "hr_assistant"
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
DB_PATH = Path(os.getenv("HR_DB_PATH", "./data/hr_assistant.db")).expanduser().resolve()
ARTIFACT_DIR = Path(os.getenv("HR_ARTIFACT_DIR", "./data/artifacts")).expanduser().resolve()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
