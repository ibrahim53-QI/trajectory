import socket

import pytest
from fastapi.testclient import TestClient

from app.api.application import create_app
from app.core.config import Settings


def test_health_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Test API")
    monkeypatch.setenv("CORS_ORIGINS", '["http://localhost:4000"]')
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:1")
    app = create_app(Settings())

    assert app.title == "Test API"
    with TestClient(app) as client:
        response = client.get("/health", headers={"Origin": "http://localhost:4000"})
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "service": "trajectory-api"}
        assert response.headers["access-control-allow-origin"] == "http://localhost:4000"
        denied = client.get("/health", headers={"Origin": "http://localhost:3000"})
        assert "access-control-allow-origin" not in denied.headers


def test_unavailable_database_keeps_health_independent(monkeypatch: pytest.MonkeyPatch) -> None:
    # Reserve a local port without listening. Never interrupt the development server.
    with socket.socket() as unused:
        unused.bind(("127.0.0.1", 0))
        settings = Settings()
        offline = settings.database_url.set(port=unused.getsockname()[1])
        monkeypatch.setattr(Settings, "database_url", property(lambda self: offline))
        with TestClient(create_app(settings)) as client:
            response = client.get("/ready")
            assert response.status_code == 503
            assert response.json() == {"detail": "Database unavailable"}
            failed = client.get(
                "/api/v1/goals/current", headers={"Origin": "http://localhost:3000"}
            )
            assert failed.status_code == 503
            assert failed.json() == response.json()
            assert failed.headers["access-control-allow-origin"] == "http://localhost:3000"
            assert client.get("/health").status_code == 200


def test_goal_cors_preflight():
    with TestClient(create_app(Settings())) as client:
        headers = {
            "Origin": "http://127.0.0.1:3000",
            "Access-Control-Request-Method": "DELETE",
        }
        assert client.options("/api/v1/goals", headers=headers).status_code == 200
        headers["Origin"] = "http://localhost:3001"
        assert client.options("/api/v1/goals", headers=headers).status_code == 400
