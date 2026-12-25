from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_defaults_without_ollama() -> None:
    settings = Settings()
    assert settings.app_name == "Trajectory API"
    assert settings.app_env == "development"
    assert not settings.debug
    assert (settings.api_host, settings.api_port) == ("127.0.0.1", 8000)
    assert settings.log_level == "info"
    assert settings.ollama_model is None
    assert settings.ollama_embedding_model is None


def test_environment_overrides_dotenv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = tmp_path / ".env"
    env.write_text("APP_ENV=test\nAPI_PORT=8001\nPOSTGRES_DB=from_file\n", encoding="utf-8")
    monkeypatch.setenv("API_PORT", "9000")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("LOG_LEVEL", "warning")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11435")
    monkeypatch.setenv("OLLAMA_MODEL", "local-chat")
    monkeypatch.setenv("OLLAMA_EMBEDDING_MODEL", "local-embed")
    settings = Settings(_env_file=env)
    assert settings.app_env == "test"
    assert settings.api_port == 9000
    assert settings.postgres_db == "test_db"
    assert settings.debug
    assert settings.log_level == "warning"
    assert settings.ollama_base_url.port == 11435
    assert settings.ollama_model == "local-chat"
    assert settings.ollama_embedding_model == "local-embed"


@pytest.mark.parametrize("key", ["POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD"])
def test_required_credentials(key: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(key)
    with pytest.raises(ValidationError, match=key.lower()) as error:
        Settings()
    assert "test-only" not in str(error.value)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("POSTGRES_PASSWORD", ""),
        ("POSTGRES_PASSWORD", "   "),
        ("POSTGRES_DB", " "),
        ("POSTGRES_DB", "padded "),
        ("POSTGRES_USER", ""),
        ("API_PORT", "0"),
        ("API_PORT", "65536"),
        ("APP_ENV", "unknown"),
        ("LOG_LEVEL", "unknown"),
        ("OLLAMA_BASE_URL", "file:///tmp"),
        ("OLLAMA_BASE_URL", "http://user:test-only@localhost:11434"),
        ("OLLAMA_BASE_URL", "http://localhost:11434?token=test-only"),
        ("CORS_ORIGINS", '["*"]'),
        ("CORS_ORIGINS", '["https://example.org/path"]'),
    ],
)
def test_invalid_configuration(key: str, value: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(key, value)
    with pytest.raises(ValidationError, match=key.lower()) as error:
        Settings()
    assert "test-only" not in str(error.value)


def test_database_url_and_secret_redaction() -> None:
    settings = Settings()
    url = settings.database_url
    assert url.drivername == "postgresql+psycopg"
    assert (url.host, url.port) == ("127.0.0.1", 5432)
    assert (url.username, url.database) == ("test_user", "test_db")
    assert url.password == "test-only:@/?#%"
    for representation in (
        str(settings),
        repr(settings),
        settings.model_dump_json(),
        str(url),
        repr(url),
    ):
        assert "test-only" not in representation
