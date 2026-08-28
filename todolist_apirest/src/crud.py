"""Data-access functions that talk to SQLite directly through sqlite3."""

import sqlite3
from datetime import datetime, timezone
from typing import Optional

from .models import Todo, TodoStatus
from .schemas import TodoCreate, TodoUpdate


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_todo(connection: sqlite3.Connection, todo: TodoCreate) -> Todo:
    timestamp = _now()
    cursor = connection.execute(
        """
        INSERT INTO todos (title, description, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (todo.title, todo.description, TodoStatus.PENDING.value, timestamp, timestamp),
    )
    connection.commit()
    created = get_todo(connection, cursor.lastrowid)
    assert created is not None
    return created


def get_todo(connection: sqlite3.Connection, todo_id: int) -> Optional[Todo]:
    row = connection.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    return Todo.from_row(row) if row else None


def get_todos(connection: sqlite3.Connection, status: Optional[TodoStatus] = None) -> list[Todo]:
    if status is None:
        rows = connection.execute("SELECT * FROM todos ORDER BY id").fetchall()
    else:
        rows = connection.execute(
            "SELECT * FROM todos WHERE status = ? ORDER BY id", (status.value,)
        ).fetchall()
    return [Todo.from_row(row) for row in rows]


def update_todo(connection: sqlite3.Connection, todo_id: int, todo_update: TodoUpdate) -> Optional[Todo]:
    existing = get_todo(connection, todo_id)
    if existing is None:
        return None

    changes = todo_update.model_dump(exclude_unset=True)
    if not changes:
        return existing

    changes = {key: (value.value if isinstance(value, TodoStatus) else value) for key, value in changes.items()}
    changes["updated_at"] = _now()

    assignments = ", ".join(f"{key} = ?" for key in changes)
    values = [*changes.values(), todo_id]

    connection.execute(f"UPDATE todos SET {assignments} WHERE id = ?", values)
    connection.commit()
    return get_todo(connection, todo_id)


def delete_todo(connection: sqlite3.Connection, todo_id: int) -> bool:
    cursor = connection.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    connection.commit()
    return cursor.rowcount > 0
