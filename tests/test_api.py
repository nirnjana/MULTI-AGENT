from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["documents"] >= 5


def test_chat_returns_agent_sources_and_session():
    with TestClient(app) as client:
        response = client.post("/api/chat", json={"message": "When will my refund arrive?"})
        assert response.status_code == 200
        body = response.json()
        assert body["agent"] == "billing"
        assert "billing" in body["agents"]
        assert body["session_id"]
        assert body["sources"]


def test_blank_message_is_rejected():
    with TestClient(app) as client:
        response = client.post("/api/chat", json={"message": "   "})
        assert response.status_code == 422
