"""HTTP routes for the /api/todos resource."""

import sqlite3
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import status as http_status

from .. import crud
from ..database import get_db
from ..models import TodoStatus
from ..schemas import TodoCreate, TodoRead, TodoUpdate

router = APIRouter(prefix="/api/todos", tags=["todos"])


@router.get("", response_model=list[TodoRead])
def list_todos(
    status: Optional[TodoStatus] = Query(default=None, description="Filter todos by status"),
    connection: sqlite3.Connection = Depends(get_db),
) -> list[TodoRead]:
    todos = crud.get_todos(connection, status=status)
    return [TodoRead.model_validate(todo) for todo in todos]


@router.get("/{todo_id}", response_model=TodoRead)
def get_todo(todo_id: int, connection: sqlite3.Connection = Depends(get_db)) -> TodoRead:
    todo = crud.get_todo(connection, todo_id)
    if todo is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found",
        )
    return TodoRead.model_validate(todo)


@router.post("", response_model=TodoRead, status_code=http_status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate, connection: sqlite3.Connection = Depends(get_db)) -> TodoRead:
    created = crud.create_todo(connection, todo)
    return TodoRead.model_validate(created)


@router.patch("/{todo_id}", response_model=TodoRead)
def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    connection: sqlite3.Connection = Depends(get_db),
) -> TodoRead:
    updated = crud.update_todo(connection, todo_id, todo_update)
    if updated is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found",
        )
    return TodoRead.model_validate(updated)


@router.delete("/{todo_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, connection: sqlite3.Connection = Depends(get_db)) -> None:
    deleted = crud.delete_todo(connection, todo_id)
    if not deleted:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found",
        )
