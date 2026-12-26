import os
from secrets import token_hex
from uuid import uuid4

import psycopg
import pytest
from alembic.config import Config
from psycopg import sql
from pydantic import SecretStr
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool

from alembic import command
from app.core.config import PROJECT_ROOT, AdminSettings, Settings
from app.database.provision import provision


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--integration", action="store_true", help="Run disposable PostgreSQL tests")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if not config.getoption("--integration"):
        for item in items:
            if "integration" in item.keywords:
                item.add_marker(pytest.mark.skip(reason="Pass --integration for PostgreSQL tests"))


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Never read developer credentials or depend on ambient API settings."""
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    for name in list(os.environ):
        if name.lower() in AdminSettings.model_fields:
            monkeypatch.delenv(name)
    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("APP_DB_USER", "test_user")
    monkeypatch.setenv("APP_DB_PASSWORD", "test-only:@/?#%")


@pytest.fixture(scope="module")
def database():
    owner = AdminSettings()
    suffix = uuid4().hex
    name = "trajectory_test_" + suffix
    role = "test_app_" + suffix
    settings = owner.model_copy(
        update={
            "postgres_db": name,
            "app_db_user": role,
            "app_db_password": SecretStr(token_hex(32)),
        }
    )
    assert name != owner.postgres_db and role != owner.app_db_user
    maintenance = owner.admin_url.set(database="postgres")
    with psycopg.connect(
        **maintenance.translate_connect_args(database="dbname", username="user"),
        autocommit=True,
        connect_timeout=5,
    ) as admin:
        # Enter cleanup only after CREATE succeeds. Never reuse a supplied database.
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        created_role = False
        try:
            engine = create_engine(
                settings.admin_url,
                poolclass=NullPool,
                connect_args={"options": "-c search_path=public"},
            )
            with engine.connect() as conn:
                assert conn.scalar(text("SELECT current_database()")) == name
                conn.rollback()
                config = Config(str(PROJECT_ROOT / "backend" / "alembic.ini"))
                config.attributes["connection"] = conn
                command.upgrade(config, "head")
                command.check(config)
                assert conn.scalar(text("SELECT version_num FROM public.alembic_version")) == "0005"
                assert conn.scalar(text("SELECT count(*) FROM trajectory.skill_reports")) == 0
                assert (
                    conn.scalar(text("SELECT to_regclass('trajectory.career_goals')")) is not None
                )
                assert conn.scalar(text("SELECT to_regnamespace('trajectory')")) is not None
                conn.rollback()
                command.downgrade(config, "base")
                assert conn.scalar(text("SELECT to_regnamespace('trajectory')")) is None
                conn.rollback()
                command.upgrade(config, "head")
                assert conn.scalar(text("SELECT version_num FROM public.alembic_version")) == "0005"
            provision(settings, require_new=True)
            created_role = True
            provision(settings)
            yield settings
        finally:
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))
            if created_role:
                admin.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(role)))
