import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

@pytest.fixture
def client():
    storage = get_storage()
    storage.clear()
    return TestClient(app)

def test_create_task_success(client):
    response = client.post("/tasks", json={
        "title": "Test Task",
        "description": "Test desc",
        "status": "todo",
        "priority": 3
    }, headers={"X-User-Id": "10"})
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"

def test_create_task_validation_error(client):
    response = client.post("/tasks", json={
        "title": "ab",
        "priority": 3
    }, headers={"X-User-Id": "10"})
    assert response.status_code == 422

def test_missing_user_id(client):
    response = client.post("/tasks", json={
        "title": "Task",
        "priority": 3
    })
    assert response.status_code == 401

def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json={"title": "Task1", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task2", "priority": 3}, headers={"X-User-Id": "20"})
    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Task1"

def test_filtering(client):
    client.post("/tasks", json={"title": "Low priority", "priority": 2}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "High priority", "priority": 4, "status": "done"}, headers={"X-User-Id": "10"})
    response = client.get("/tasks?min_priority=3&status=done", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "High priority"

def test_update_status(client):
    resp = client.post("/tasks", json={"title": "Task", "priority": 3}, headers={"X-User-Id": "10"})
    task_id = resp.json()["id"]
    response = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers={"X-User-Id": "10"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"

def test_task_not_found(client):
    response = client.get("/tasks/999", headers={"X-User-Id": "10"})
    assert response.status_code == 404

def test_delete_task(client):
    resp = client.post("/tasks", json={"title": "To delete", "priority": 3}, headers={"X-User-Id": "10"})
    task_id = resp.json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 204

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}