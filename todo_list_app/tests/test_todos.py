"""Tests for the /api/todos endpoints.

Each test gets a fresh, isolated SQLite database via the `client` fixture, so
tests are independent from each other and can run in any order.
"""

import os
import sqlite3
import tempfile
from typing import Iterator

import pytest
from fastapi.testclient import TestClient

from api_rest.database import get_db, init_db
from api_rest.main import app


@pytest.fixture()
def client() -> Iterator[TestClient]:
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    init_db(db_path)

    def override_get_db() -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
        finally:
            connection.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)

    try:
        yield test_client
    finally:
        app.dependency_overrides.clear()
        os.remove(db_path)


def create_sample_todo(client: TestClient, title: str = "Buy milk", description: str | None = "2 liters") -> dict:
    payload: dict = {"title": title}
    if description is not None:
        payload["description"] = description
    response = client.post("/api/todos", json=payload)
    assert response.status_code == 201
    return response.json()


class TestCreateTodo:
    def test_create_todo_with_title_and_description(self, client: TestClient) -> None:
        response = client.post("/api/todos", json={"title": "Buy milk", "description": "2 liters"})

        assert response.status_code == 201
        body = response.json()
        assert body["title"] == "Buy milk"
        assert body["description"] == "2 liters"
        assert body["status"] == "pending"
        assert isinstance(body["id"], int)
        assert "created_at" in body
        assert "updated_at" in body

    def test_create_todo_with_only_title(self, client: TestClient) -> None:
        response = client.post("/api/todos", json={"title": "Walk the dog"})

        assert response.status_code == 201
        body = response.json()
        assert body["title"] == "Walk the dog"
        assert body["description"] is None
        assert body["status"] == "pending"

    def test_create_todo_without_title_returns_422(self, client: TestClient) -> None:
        response = client.post("/api/todos", json={"description": "missing title"})

        assert response.status_code == 422

    def test_create_todo_with_empty_title_returns_422(self, client: TestClient) -> None:
        response = client.post("/api/todos", json={"title": ""})

        assert response.status_code == 422

    def test_create_todo_with_wrong_title_type_returns_422(self, client: TestClient) -> None:
        response = client.post("/api/todos", json={"title": 12345})

        assert response.status_code == 422

    def test_create_todo_with_unknown_field_returns_422(self, client: TestClient) -> None:
        response = client.post("/api/todos", json={"title": "Valid title", "unexpected": "field"})

        assert response.status_code == 422


class TestListTodos:
    def test_list_todos_is_empty_by_default(self, client: TestClient) -> None:
        response = client.get("/api/todos")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_todos_returns_created_todos(self, client: TestClient) -> None:
        create_sample_todo(client, title="Task 1")
        create_sample_todo(client, title="Task 2")

        response = client.get("/api/todos")

        assert response.status_code == 200
        titles = {todo["title"] for todo in response.json()}
        assert titles == {"Task 1", "Task 2"}

    def test_list_todos_filtered_by_pending_status(self, client: TestClient) -> None:
        pending = create_sample_todo(client, title="Pending task")
        done = create_sample_todo(client, title="Done task")
        client.patch(f"/api/todos/{done['id']}", json={"status": "done"})

        response = client.get("/api/todos", params={"status": "pending"})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["id"] == pending["id"]

    def test_list_todos_filtered_by_done_status(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="To be finished")
        client.patch(f"/api/todos/{created['id']}", json={"status": "done"})
        create_sample_todo(client, title="Still pending")

        response = client.get("/api/todos", params={"status": "done"})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["id"] == created["id"]
        assert body[0]["status"] == "done"

    def test_list_todos_with_invalid_status_returns_422(self, client: TestClient) -> None:
        response = client.get("/api/todos", params={"status": "not-a-status"})

        assert response.status_code == 422


class TestGetTodo:
    def test_get_existing_todo(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Read a book")

        response = client.get(f"/api/todos/{created['id']}")

        assert response.status_code == 200
        assert response.json() == created

    def test_get_missing_todo_returns_404(self, client: TestClient) -> None:
        response = client.get("/api/todos/999999")

        assert response.status_code == 404
        assert response.json()["detail"] == "Todo with id 999999 not found"

    def test_get_todo_with_non_integer_id_returns_422(self, client: TestClient) -> None:
        response = client.get("/api/todos/not-an-id")

        assert response.status_code == 422


class TestUpdateTodo:
    def test_update_title(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Old title")

        response = client.patch(f"/api/todos/{created['id']}", json={"title": "New title"})

        assert response.status_code == 200
        body = response.json()
        assert body["title"] == "New title"
        assert body["description"] == created["description"]
        assert body["status"] == "pending"

    def test_update_description(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Task")

        response = client.patch(f"/api/todos/{created['id']}", json={"description": "Updated description"})

        assert response.status_code == 200
        assert response.json()["description"] == "Updated description"

    def test_update_status_to_done(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Task")

        response = client.patch(f"/api/todos/{created['id']}", json={"status": "done"})

        assert response.status_code == 200
        assert response.json()["status"] == "done"

    def test_update_multiple_fields_at_once(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Task")

        response = client.patch(
            f"/api/todos/{created['id']}",
            json={"title": "New title", "description": "New description", "status": "done"},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["title"] == "New title"
        assert body["description"] == "New description"
        assert body["status"] == "done"

    def test_update_missing_todo_returns_404(self, client: TestClient) -> None:
        response = client.patch("/api/todos/999999", json={"title": "Does not matter"})

        assert response.status_code == 404
        assert response.json()["detail"] == "Todo with id 999999 not found"

    def test_update_with_invalid_status_returns_422(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Task")

        response = client.patch(f"/api/todos/{created['id']}", json={"status": "archived"})

        assert response.status_code == 422

    def test_update_with_unknown_field_returns_422(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Task")

        response = client.patch(f"/api/todos/{created['id']}", json={"unexpected": "field"})

        assert response.status_code == 422


class TestDeleteTodo:
    def test_delete_existing_todo(self, client: TestClient) -> None:
        created = create_sample_todo(client, title="Temporary task")

        response = client.delete(f"/api/todos/{created['id']}")

        assert response.status_code == 204
        assert client.get(f"/api/todos/{created['id']}").status_code == 404

    def test_delete_missing_todo_returns_404(self, client: TestClient) -> None:
        response = client.delete("/api/todos/999999")

        assert response.status_code == 404
        assert response.json()["detail"] == "Todo with id 999999 not found"


class TestDocs:
    def test_openapi_docs_are_available(self, client: TestClient) -> None:
        response = client.get("/docs")

        assert response.status_code == 200

    def test_openapi_schema_lists_todo_endpoints(self, client: TestClient) -> None:
        response = client.get("/openapi.json")

        assert response.status_code == 200
        paths = response.json()["paths"]
        assert "/api/todos" in paths
        assert "/api/todos/{todo_id}" in paths
