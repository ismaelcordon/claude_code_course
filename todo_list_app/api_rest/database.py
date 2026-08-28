"""SQLite connection handling and schema initialization (plain sqlite3, no ORM)."""

import sqlite3
from pathlib import Path
from typing import Iterator, Union

DATABASE_PATH = Path(__file__).resolve().parent.parent / "todos.db"


def get_connection(database_path: Union[Path, str] = DATABASE_PATH) -> sqlite3.Connection:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path: Union[Path, str] = DATABASE_PATH) -> None:
    connection = get_connection(database_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'done')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def get_db() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency that yields a request-scoped SQLite connection."""
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()
