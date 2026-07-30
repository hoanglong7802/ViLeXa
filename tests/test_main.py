import uuid

import pytest
from fastapi.testclient import TestClient

from api.v1.chat import get_chat_service
from backend.main import app

client = TestClient(app)


def test_healthcheck():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


class _StubChatService:
    """Stands in for ChatService so the endpoint can be tested offline.

    The real service calls Gemini and queries Qdrant, so exercising it here
    would require live credentials, a populated vector store, and a network
    round trip per test run.
    """

    def __init__(self):
        self.session_store = {}
        self.calls = []

    def respond(self, message: str, session_id: str | None = None) -> dict:
        self.calls.append((message, session_id))
        return {
            "answer": "Theo Điều 1, câu trả lời là ...",
            "sources": [{"document": "Luật mẫu", "article": "Điều 1"}],
        }


@pytest.fixture
def stub_chat_service():
    stub = _StubChatService()
    app.dependency_overrides[get_chat_service] = lambda: stub
    yield stub
    app.dependency_overrides.pop(get_chat_service, None)


@pytest.fixture
def auth_headers():
    """Register a throwaway user and return its bearer header."""
    credentials = {
        "username": f"pytest_{uuid.uuid4().hex[:12]}",
        "password": "pytest-password-123",
    }

    register = client.post("/api/v1/auth/register", json=credentials)
    assert register.status_code == 201, register.text

    login = client.post("/api/v1/auth/login", json=credentials)
    assert login.status_code == 200, login.text

    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_chat_requires_authentication():
    """The endpoint is auth-protected; an anonymous call must be rejected."""
    response = client.post("/api/v1/chat", json={"message": "Xin chào"})
    assert response.status_code == 401


def test_chat_endpoint(auth_headers, stub_chat_service):
    response = client.post(
        "/api/v1/chat",
        json={"message": "Xin chào, cho tôi hỏi về luật giao thông"},
        headers=auth_headers,
    )

    assert response.status_code == 200, response.text
    data = response.json()
    assert isinstance(data["reply"], str)
    assert data["reply"]
    assert data["session_id"]
    assert stub_chat_service.calls, "the endpoint should have called the service"


def test_chat_rejects_unknown_session(auth_headers, stub_chat_service):
    response = client.post(
        "/api/v1/chat",
        json={"message": "Xin chào", "session_id": str(uuid.uuid4())},
        headers=auth_headers,
    )
    assert response.status_code == 404
