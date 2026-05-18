import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

@pytest.fixture
def client():
    storage = get_storage()
    storage.clear()
    return TestClient(app)

def test_users_me(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 200
    assert response.json()["id"] == 10

def test_missing_auth_header(client):
    response = client.get("/users/me")
    assert response.status_code == 401

def test_user_cannot_access_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403

def test_admin_can_access_stats(client):
    client.post("/tasks", json={"title": "Task1", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task2", "priority": 4, "status": "done"}, headers={"X-User-Id": "10"})
    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    assert response.json()["total_tasks"] == 2

def test_user_cannot_delete_foreign_task(client):
    resp = client.post("/tasks", json={"title": "Foreign", "priority": 3}, headers={"X-User-Id": "20"})
    task_id = resp.json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404

def test_admin_can_delete_any_task(client):
    resp = client.post("/tasks", json={"title": "To delete", "priority": 3}, headers={"X-User-Id": "20"})
    task_id = resp.json()["id"]
    response = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 204