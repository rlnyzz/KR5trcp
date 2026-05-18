import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_websocket_connect():
    client = TestClient(app)
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.send_json({"type": "message", "text": "Hello"})
        data = ws.receive_json()
        assert data["type"] == "message"
        assert data["text"] == "Hello"

def test_two_clients_same_room():
    client = TestClient(app)
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws1:
        with client.websocket_connect("/ws/rooms/test?username=bob") as ws2:
            ws1.send_json({"type": "message", "text": "Hi all"})
            data1 = ws1.receive_json()
            data2 = ws2.receive_json()
            assert data1["text"] == "Hi all"
            assert data2["text"] == "Hi all"

def test_long_message_error():
    client = TestClient(app)
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.send_json({"type": "message", "text": "a" * 301})
        data = ws.receive_json()
        assert data["type"] == "error"
        assert "too long" in data["detail"]

def test_missing_username():
    client = TestClient(app)
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/test"):
            pass