"""Explicit browser suite. Run after building the frontend with default local ports."""

import os
import subprocess
import sys
import time
from contextlib import contextmanager
from urllib.error import URLError
from urllib.request import urlopen

import pytest

from app.core.config import PROJECT_ROOT

FRONTEND = PROJECT_ROOT / "frontend"


@contextmanager
def server(command, url, cwd, env):
    process = subprocess.Popen(command, cwd=cwd, env=env)
    try:
        for _ in range(100):
            if process.poll() is not None:
                pytest.fail("Test server exited. Check availability of ports 8000 and 3000.")
            try:
                with urlopen(url, timeout=2) as response:
                    if response.status == 200:
                        break
            except URLError:
                pass
            time.sleep(0.15)
        else:
            pytest.fail(f"Test server unavailable at {url}")
        yield process
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=15)


@pytest.mark.integration
def test_dashboard_round_trip(database):
    assert database.postgres_db.startswith("trajectory_test_")
    api_env = dict(
        os.environ,
        APP_DB_USER=database.app_db_user,
        APP_NAME=database.postgres_db,
        APP_DB_PASSWORD=database.app_db_password.get_secret_value(),
        POSTGRES_DB=database.postgres_db,
        API_HOST="127.0.0.1",
        API_PORT="8000",
        CORS_ORIGINS='["http://127.0.0.1:3000"]',
    )
    web_env = {k: v for k, v in os.environ.items() if not k.startswith(("POSTGRES_", "APP_DB_"))}
    for phase in ("create", "restart"):
        with (
            server(
                [sys.executable, "-m", "app.main"],
                "http://127.0.0.1:8000/ready",
                PROJECT_ROOT / "backend",
                api_env,
            ) as api,
            server(
                [
                    "node",
                    "node_modules/next/dist/bin/next",
                    "start",
                    "-H",
                    "127.0.0.1",
                    "-p",
                    "3000",
                ],
                "http://127.0.0.1:3000",
                FRONTEND,
                web_env,
            ) as web,
        ):
            assert api.poll() is None and web.poll() is None
            subprocess.run(
                ["node", "tests/goals.mjs", phase, database.postgres_db],
                cwd=FRONTEND,
                env=web_env,
                check=True,
                timeout=90,
            )
