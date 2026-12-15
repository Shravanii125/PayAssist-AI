"""
SQLite chat history storage for PayAssist AI.

Stores every conversation permanently so customers can review
past chats and see how many of their issues were handled.
"""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "payassist_chats.db"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_chat_database() -> None:
    """Create the messages table if it does not exist."""

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                route TEXT,
                reasoning TEXT,
                kb_sources TEXT,
                ticket_id TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_messages_user "
            "ON messages(user_id, session_id)"
        )


def save_exchange(
    session_id: str,
    user_id: int,
    user_message: str,
    assistant_message: str,
    route: str | None = None,
    reasoning: str | None = None,
    kb_sources: list[dict[str, Any]] | None = None,
    ticket_id: str | None = None,
) -> str:
    """Save one customer message and the assistant's reply."""

    initialize_chat_database()
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO messages (session_id, user_id, role, content, created_at)
            VALUES (?, ?, 'user', ?, ?)
            """,
            (session_id, user_id, user_message, now),
        )
        connection.execute(
            """
            INSERT INTO messages (
                session_id, user_id, role, content,
                route, reasoning, kb_sources, ticket_id, created_at
            )
            VALUES (?, ?, 'assistant', ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                user_id,
                assistant_message,
                route,
                reasoning,
                json.dumps(kb_sources or []),
                ticket_id,
                now,
            ),
        )

    return now


def get_session_owner(session_id: str) -> int | None:
    """Return the user who owns a session, or None if it is new."""

    initialize_chat_database()

    with get_connection() as connection:
        row = connection.execute(
            "SELECT user_id FROM messages WHERE session_id = ? LIMIT 1",
            (session_id,),
        ).fetchone()

    return row["user_id"] if row else None


def get_chat_history(
    session_id: str,
    user_id: int,
    limit: int = 20,
) -> list[dict[str, str]]:
    """Return the latest messages as role/content pairs for the LLM."""

    initialize_chat_database()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT role, content FROM messages
            WHERE session_id = ? AND user_id = ?
            ORDER BY id DESC LIMIT ?
            """,
            (session_id, user_id, limit),
        ).fetchall()

    return [dict(row) for row in reversed(rows)]


def get_messages(session_id: str, user_id: int) -> list[dict[str, Any]]:
    """Return the full conversation with routing details."""

    initialize_chat_database()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT role, content, route, reasoning, kb_sources,
                   ticket_id, created_at AS timestamp
            FROM messages
            WHERE session_id = ? AND user_id = ?
            ORDER BY id
            """,
            (session_id, user_id),
        ).fetchall()

    messages = []

    for row in rows:
        message = dict(row)
        message["kb_sources"] = json.loads(message["kb_sources"] or "[]")
        messages.append(message)

    return messages


def list_conversations(user_id: int) -> list[dict[str, Any]]:
    """Return a user's conversations, most recent first."""

    initialize_chat_database()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                m.session_id,
                MIN(m.created_at) AS started_at,
                MAX(m.created_at) AS last_at,
                COALESCE(SUM(m.role = 'user'), 0) AS questions,
                COALESCE(SUM(m.role = 'assistant'
                             AND m.ticket_id IS NOT NULL), 0) AS tickets,
                COALESCE(SUM(m.role = 'assistant'
                             AND m.route = 'escalation'), 0) AS escalations,
                (
                    SELECT f.content FROM messages f
                    WHERE f.session_id = m.session_id
                      AND f.user_id = m.user_id AND f.role = 'user'
                    ORDER BY f.id LIMIT 1
                ) AS title
            FROM messages m
            WHERE m.user_id = ?
            GROUP BY m.session_id
            ORDER BY MAX(m.id) DESC
            """,
            (user_id,),
        ).fetchall()

    conversations = []

    for row in rows:
        item = dict(row)
        title = (item["title"] or "Conversation").strip()
        item["title"] = title if len(title) <= 60 else title[:57] + "..."
        conversations.append(item)

    return conversations


def delete_conversation(session_id: str, user_id: int) -> int:
    """Delete one conversation and return the number of messages removed."""

    initialize_chat_database()

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM messages WHERE session_id = ? AND user_id = ?",
            (session_id, user_id),
        )

    return cursor.rowcount


def get_stats(user_id: int) -> dict[str, int]:
    """Summarise how the assistant has handled a user's requests."""

    initialize_chat_database()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(DISTINCT session_id) AS conversations,
                COALESCE(SUM(role = 'user'), 0) AS questions,
                COALESCE(SUM(role = 'assistant' AND route = 'kb'), 0)
                    AS faq_answered,
                COALESCE(SUM(role = 'assistant' AND route = 'ticket'), 0)
                    AS tickets_raised,
                COALESCE(SUM(role = 'assistant' AND route = 'escalation'), 0)
                    AS escalated,
                COALESCE(SUM(role = 'assistant' AND route = 'chitchat'), 0)
                    AS chitchat
            FROM messages WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

    return dict(row)