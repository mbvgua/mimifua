"""Shared pytest fixtures.

The database path is overridden before the application modules are imported so
tests never touch the development database.
"""

from __future__ import annotations

import os
import re
import sqlite3
import tempfile
from pathlib import Path

TEST_ROOT = Path(tempfile.mkdtemp(prefix="mimifua-tests-"))
TEST_DB = TEST_ROOT / "test.db"

os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{TEST_DB}"
os.environ["SECRET_KEY"] = "test-only-secret-key"
os.environ["ENVIRONMENT"] = "development"
os.environ["SECURE_HTTPS_COOKIES_ONLY"] = "false"

import pytest
from fastapi.testclient import TestClient

from src.main import app

CSRF_PATTERN = re.compile(r'name="csrf_token" value="([^"]+)"')


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def csrf_for(client):
    """Return a helper that loads a page and extracts its CSRF token."""

    def _token(path: str) -> str:
        response = client.get(path)
        assert response.status_code == 200, path
        match = CSRF_PATTERN.search(response.text)
        assert match, f"No CSRF token found on {path}"
        return match.group(1)

    return _token


@pytest.fixture
def fetch_one():
    """Query the test database directly so assertions do not need the ORM."""

    def _fetch(sql: str, params: tuple = ()):
        connection = sqlite3.connect(TEST_DB)
        connection.row_factory = sqlite3.Row
        try:
            return connection.execute(sql, params).fetchone()
        finally:
            connection.close()

    return _fetch
