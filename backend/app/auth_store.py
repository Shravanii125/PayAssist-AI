
"""
SQLite user account storage for PayAssist AI.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "payassist_users.db"


def get_connection() -> sqlite3.Connection:
    """Create a database connection."""

    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_user_database() -> None:
    """Create the users table if it does not exist."""

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def create_user(
    name: str,
    email: str,
    password_hash: str,
) -> dict[str, Any]:
    """Create and return a registered user."""

    initialize_user_database()

    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO users (name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), email.strip().lower(), password_hash, created_at),
        )

        user_id = cursor.lastrowid

    return get_user_by_id(user_id)


def get_user_by_email(email: str) -> dict[str, Any] | None:
    """Find a user using their email address."""

    initialize_user_database()

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()

    return dict(row) if row else None


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    """Find a user using their ID."""

    initialize_user_database()

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    return dict(row) if row else None
