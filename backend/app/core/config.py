"""Shared local configuration for the API and database client."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import AnyHttpUrl, Field, SecretStr, StringConstraints, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

PROJECT_ROOT = Path(__file__).resolve().parents[3]
NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        dotenv_filtering="only_existing",
        hide_input_in_errors=True,
    )

    app_name: NonEmpty = "Trajectory API"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_host: NonEmpty = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    log_level: Literal["debug", "info", "warning", "error", "critical"] = "info"
    cors_origins: list[AnyHttpUrl] = [
        AnyHttpUrl("http://localhost:3000"),
        AnyHttpUrl("http://127.0.0.1:3000"),
    ]

    postgres_db: str
    app_db_user: str = Field(pattern=r"^[a-z_][a-z0-9_]{0,62}$")
    app_db_password: SecretStr = Field(repr=False, exclude=True)

    ollama_base_url: AnyHttpUrl = AnyHttpUrl("http://127.0.0.1:11434")
    ollama_model: NonEmpty | None = None
    ollama_embedding_model: NonEmpty | None = None

    @field_validator("postgres_db")
    @classmethod
    def validate_database_name(cls, value: str) -> str:
        if not value or value != value.strip():
            raise ValueError("Use a nonempty name without surrounding whitespace")
        return value

    @field_validator("app_db_password")
    @classmethod
    def require_password(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError("APP_DB_PASSWORD must not be blank")
        return value

    @field_validator("ollama_base_url")
    @classmethod
    def validate_ollama_url(cls, url: AnyHttpUrl) -> AnyHttpUrl:
        if url.username or url.password or url.query is not None or url.fragment is not None:
            raise ValueError("Use a base URL without credentials, query or fragment")
        return url

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, origins: list[AnyHttpUrl]) -> list[AnyHttpUrl]:
        for origin in origins:
            if (
                origin.username
                or origin.password
                or origin.path != "/"
                or origin.query is not None
                or origin.fragment is not None
                or "*" in origin.host
            ):
                raise ValueError("CORS origins must contain only scheme, host and optional port")
        return origins

    @property
    def database_url(self) -> URL:
        """Build a driver URL without interpolating or logging the password."""
        return URL.create(
            "postgresql+psycopg",
            username=self.app_db_user,
            password=self.app_db_password.get_secret_value(),
            host="127.0.0.1",
            port=5432,
            database=self.postgres_db,
        )


class AdminSettings(Settings):
    """Only administrative commands load the Compose credentials."""

    postgres_user: NonEmpty
    postgres_password: SecretStr = Field(repr=False, exclude=True)

    @property
    def admin_url(self) -> URL:
        if self.postgres_user == self.app_db_user or self.postgres_password == self.app_db_password:
            raise ValueError("Use separate administrative and application credentials")
        if not self.postgres_password.get_secret_value().strip():
            raise ValueError("POSTGRES_PASSWORD must not be blank")
        return self.database_url.set(
            username=self.postgres_user, password=self.postgres_password.get_secret_value()
        )
