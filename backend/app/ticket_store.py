
"""
SQLite ticket storage for PayAssist AI.

Stores support tickets permanently and associates new tickets
with the user account that created them.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "payassist_tickets.db"


def get_connection() -> sqlite3.Connection:
    """Create a connection to the SQLite database."""

    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_ticket_database() -> None:
    """Create the tickets table and safely migrate older databases."""

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                summary TEXT NOT NULL,
                suggested_owner TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(tickets)"
            ).fetchall()
        }

        if "user_id" not in columns:
            connection.execute(
                "ALTER TABLE tickets ADD COLUMN user_id INTEGER"
            )


def create_ticket(
    ticket: dict[str, Any],
    session_id: str,
    user_id: int,
) -> dict[str, Any]:
    """Save a new ticket and associate it with its owner."""

    initialize_ticket_database()

    now = datetime.now(timezone.utc).isoformat()

    ticket_id = (
        f"PAY-{datetime.now(timezone.utc):%Y%m%d}-"
        f"{uuid4().hex[:6].upper()}"
    )

    ticket_record = {
        "ticket_id": ticket_id,
        "session_id": session_id,
        "user_id": user_id,
        "category": ticket["category"],
        "priority": ticket["priority"],
        "summary": ticket["summary"],
        "suggested_owner": ticket["suggested_owner"],
        "status": "Open",
        "created_at": now,
        "updated_at": now,
    }

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO tickets (
                ticket_id,
                session_id,
                user_id,
                category,
                priority,
                summary,
                suggested_owner,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_record["ticket_id"],
                ticket_record["session_id"],
                ticket_record["user_id"],
                ticket_record["category"],
                ticket_record["priority"],
                ticket_record["summary"],
                ticket_record["suggested_owner"],
                ticket_record["status"],
                ticket_record["created_at"],
                ticket_record["updated_at"],
            ),
        )

    return ticket_record


def get_ticket(
    ticket_id: str,
    user_id: int | None = None,
) -> dict[str, Any] | None:
    """Retrieve a ticket, optionally restricting access to its owner."""

    initialize_ticket_database()

    with get_connection() as connection:
        if user_id is None:
            row = connection.execute(
                "SELECT * FROM tickets WHERE ticket_id = ?",
                (ticket_id,),
            ).fetchone()
        else:
            row = connection.execute(
                """
                SELECT * FROM tickets
                WHERE ticket_id = ? AND user_id = ?
                """,
                (ticket_id, user_id),
            ).fetchone()

    return dict(row) if row else None


def get_all_tickets(
    user_id: int | None = None,
) -> list[dict[str, Any]]:
    """Retrieve tickets, optionally restricted to one user."""

    initialize_ticket_database()

    with get_connection() as connection:
        if user_id is None:
            rows = connection.execute(
                "SELECT * FROM tickets ORDER BY created_at DESC"
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT * FROM tickets
                WHERE user_id = ?
                ORDER BY created_at DESC
                """,
                (user_id,),
            ).fetchall()

    return [dict(row) for row in rows]


def update_ticket_status(
    ticket_id: str,
    status: str,
) -> dict[str, Any] | None:
    """Update a ticket's status."""

    allowed_statuses = {
        "Open",
        "In Progress",
        "Resolved",
        "Closed",
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid ticket status.")

    initialize_ticket_database()

    updated_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE tickets
            SET status = ?, updated_at = ?
            WHERE ticket_id = ?
            """,
            (status, updated_at, ticket_id),
        )

        if cursor.rowcount == 0:
            return None

    return get_ticket(ticket_id)
