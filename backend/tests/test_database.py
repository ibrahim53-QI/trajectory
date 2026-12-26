"""Opt in with pytest --integration. Only a fresh, uniquely named database is migrated."""

import pytest
from fastapi import Depends, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError, InvalidRequestError, ProgrammingError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.api.application import create_app
from app.database.session import get_session, runtime_engine, session_factory

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module", autouse=True)
def probe(database):
    with create_engine(database.admin_url, poolclass=NullPool).begin() as conn:
        conn.execute(text("CREATE TABLE trajectory.probe (id integer PRIMARY KEY)"))


@pytest.fixture
def engine(database):
    db = runtime_engine(database.database_url)
    try:
        yield db
    finally:
        db.dispose()


def test_runtime_transactions(engine, database):
    factory = session_factory(engine)
    with factory() as session:
        with session.begin():
            assert session.scalar(text("SELECT current_user")) == database.app_db_user
            session.execute(text("INSERT INTO trajectory.probe VALUES (1)"))
        with pytest.raises(IntegrityError), session.begin():
            session.execute(text("INSERT INTO trajectory.probe VALUES (2)"))
            session.execute(text("INSERT INTO trajectory.probe VALUES (1)"))
        assert session.scalar(text("SELECT count(*) FROM trajectory.probe")) == 1
        session.execute(text("INSERT INTO trajectory.probe VALUES (3)"))
    with factory() as other:
        assert other.scalars(text("SELECT id FROM trajectory.probe")).all() == [1]
    assert engine.pool.checkedout() == 0


@pytest.mark.parametrize(
    "statement",
    [
        "CREATE TABLE trajectory.forbidden (id int)",
        "CREATE TABLE public.forbidden (id int)",
        "CREATE SCHEMA forbidden",
        "DELETE FROM public.alembic_version",
    ],
)
def test_runtime_cannot_manage_schema_or_migrations(engine, statement):
    with pytest.raises(ProgrammingError) as denied, engine.begin() as conn:
        conn.execute(text(statement))
    assert denied.value.orig.sqlstate == "42501"


def test_runtime_engine_rejects_admin(database):
    db = runtime_engine(database.admin_url)
    try:
        with pytest.raises(InvalidRequestError, match="privileged"), db.connect():
            pytest.fail("Privileged login reached application code")
    finally:
        db.dispose()


def test_request_sessions_closed_on_success_and_failure(database):
    app = create_app(database)
    factory = app.state.session_factory
    sessions = []

    @app.post("/test-rollback")
    def fail_after_insert(session: Session = Depends(get_session)):
        session.execute(text("INSERT INTO trajectory.probe VALUES (99)"))
        raise HTTPException(status_code=409, detail="Simulated conflict")

    def tracked_factory():
        session = factory()
        sessions.append(session)
        return session

    app.state.session_factory = tracked_factory
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert sessions == []
        assert client.get("/ready").json() == {"status": "ready"}
        assert client.get("/ready").status_code == 200
        assert client.post("/test-rollback").status_code == 409
        with factory() as check:
            assert check.scalar(text("SELECT count(*) FROM trajectory.probe WHERE id=99")) == 0
    assert len(set(sessions)) == 3
    for session in sessions:
        with pytest.raises(InvalidRequestError):
            session.execute(text("SELECT 1"))
