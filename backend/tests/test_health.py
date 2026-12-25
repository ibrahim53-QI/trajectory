import pytest
from fastapi.testclient import TestClient


def test_health_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Test API")
    monkeypatch.setenv("CORS_ORIGINS", '["http://localhost:4000"]')
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:1")
    # Load the ASGI entry point only after the isolated environment is in place.
    from app.main import app

    assert app.title == "Test API"
    with TestClient(app) as client:
        response = client.get("/health", headers={"Origin": "http://localhost:4000"})
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "service": "trajectory-api"}
        assert response.headers["access-control-allow-origin"] == "http://localhost:4000"
        denied = client.get("/health", headers={"Origin": "http://localhost:3000"})
        assert "access-control-allow-origin" not in denied.headers
