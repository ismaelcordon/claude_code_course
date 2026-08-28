"""Domain-level representation of a Todo, built on top of raw sqlite3 rows."""

import sqlite3
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TodoStatus(str, Enum):
    PENDING = "pending"
    DONE = "done"


@dataclass
class Todo:
    id: int
    title: str
    description: Optional[str]
    status: TodoStatus
    created_at: str
    updated_at: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Todo":
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=TodoStatus(row["status"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
