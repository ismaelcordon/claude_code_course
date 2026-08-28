"""Thin HTTP client that talks to the Todo List API using requests."""

import os
from typing import Any, Optional

import requests

API_BASE_URL = os.environ.get("TODO_API_BASE_URL", "http://127.0.0.1:8000")
TODOS_URL = f"{API_BASE_URL}/api/todos"
TIMEOUT_SECONDS = 5


class ApiError(Exception):
    """Raised when the API is unreachable or returns an error response."""


def _handle_request(method: str, url: str, **kwargs: Any) -> requests.Response:
    try:
        response = requests.request(method, url, timeout=TIMEOUT_SECONDS, **kwargs)
    except requests.exceptions.RequestException as exc:
        raise ApiError(f"Could not reach the API at {API_BASE_URL}: {exc}") from exc

    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise ApiError(f"API request failed ({response.status_code}): {detail}")

    return response


def list_todos(status: Optional[str] = None) -> list[dict]:
    params = {"status": status} if status else None
    response = _handle_request("GET", TODOS_URL, params=params)
    return response.json()


def create_todo(title: str, description: Optional[str] = None) -> dict:
    payload: dict = {"title": title}
    if description:
        payload["description"] = description
    response = _handle_request("POST", TODOS_URL, json=payload)
    return response.json()


def update_todo(todo_id: int, **fields: Any) -> dict:
    response = _handle_request("PATCH", f"{TODOS_URL}/{todo_id}", json=fields)
    return response.json()


def delete_todo(todo_id: int) -> None:
    _handle_request("DELETE", f"{TODOS_URL}/{todo_id}")
