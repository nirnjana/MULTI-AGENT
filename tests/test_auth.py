from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def test_register_login_and_profile():
    email = f"student-{uuid4().hex}@example.com"
    with TestClient(app) as client:
        registered = client.post("/api/auth/register", json={
            "name": "Capstone Student", "email": email, "password": "StrongPass123!"
        })
        assert registered.status_code == 201
        token = registered.json()["access_token"]
        profile = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert profile.status_code == 200
        assert profile.json()["email"] == email
        logged_in = client.post("/api/auth/login", json={"email": email, "password": "StrongPass123!"})
        assert logged_in.status_code == 200


def test_profile_requires_authentication():
    with TestClient(app) as client:
        assert client.get("/api/auth/me").status_code == 401

