from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.memory import memory


@pytest.fixture(autouse=True)
def clear_memory():
    memory._sessions.clear()


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_mocked(client):
    with patch("app.main.llm.generate_reply", new=AsyncMock(return_value="Mocked answer")):
        response = client.post(
            "/api/chat",
            json={"message": "Hello", "session_id": "test-session"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "reply": "Mocked answer",
        "session_id": "test-session",
    }


def test_reset(client):
    response = client.post("/api/reset", json={"session_id": "test-session"})
    assert response.status_code == 200
    assert response.json() == {"session_id": "test-session", "reset": True}


def test_chat_generates_session_id(client):
    with patch("app.main.llm.generate_reply", new=AsyncMock(return_value="Hi")):
        response = client.post("/api/chat", json={"message": "Hello"})
    assert response.status_code == 200
    assert response.json()["session_id"]
