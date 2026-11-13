"""Small SQLite persistence layer using parameterised queries."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from app.config import settings
from app.security import hash_password

DB_PATH = settings.database_path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    phone TEXT,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    service TEXT,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS subscribers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    connection = connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as connection:
        connection.executescript(SCHEMA)
        connection.execute(
            "INSERT OR IGNORE INTO users (name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
            (
                "Demo User",
                "demo@mimifua.co.ke",
                "+254700123456",
                hash_password("freshclothes"),
            ),
        )


def create_user(name: str, email: str, phone: str, password_hash: str) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO users (name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
            (name, email, phone or None, password_hash),
        )
        return int(cursor.lastrowid)


def get_user_by_email(email: str) -> sqlite3.Row | None:
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()


def save_message(
    name: str, email: str, phone: str, service: str, message: str
) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO messages (name, email, phone, service, message)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, phone or None, service or None, message),
        )


def add_subscriber(email: str) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT OR IGNORE INTO subscribers (email) VALUES (?)", (email,)
        )
