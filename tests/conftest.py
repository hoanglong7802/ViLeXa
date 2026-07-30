import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"

# Two entries are required, because the package mixes two import styles.
#
#   ROOT_DIR     - tests do `from backend.main import app`
#   BACKEND_DIR  - backend/__init__.py does `from core import config`, and
#                  backend/main.py does `from api.v1.chat import router`;
#                  those are absolute imports of modules that only exist at
#                  the top level of backend/, which is also how the Dockerfile
#                  runs the app (WORKDIR /app/backend).
#
# With only ROOT_DIR present, collection dies on
# `ModuleNotFoundError: No module named 'core'` before a single test runs.
for path in (ROOT_DIR, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import pytest  # noqa: E402  (must follow the sys.path setup above)


@pytest.fixture(scope="session", autouse=True)
def _create_tables():
    """Create the SQLite schema once per test session.

    The app normally does this in its startup event, but that same hook also
    runs chat_service.startup(), which loads the embedding models and dials
    Qdrant. Tests should not need either, so the schema is created directly
    instead of entering the TestClient context manager.
    """
    from core.database import init_db

    init_db()
