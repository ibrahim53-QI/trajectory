from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert, text
from sqlalchemy.exc import IntegrityError, ProgrammingError

from app.api.application import create_app
from app.core.config import Settings
from app.database.session import runtime_engine, session_factory
from app.models.profile import SkillReport
from app.schemas.catalog import RequirementRead
from app.schemas.profile import ReportWrite
from app.services import profile
from app.services.gaps import compare

URL = "/api/v1/profile"
GAPS = URL + "/target/gaps"
GOALS = "/api/v1/goals"
SQL = URL + "/skills/sql"


@pytest.mark.parametrize(
    "level,required,importance,current,expected,priority",
    [
        ("working", True, "high", None, None, "unassessed"),
        ("working", False, "high", None, None, "unassessed"),
        ("working", True, "high", 1, 2, "high"),
        ("foundation", True, "medium", 1, 1, "medium"),
        ("advanced", True, "low", 2, 2, "low"),
        ("working", False, "high", 1, 2, "optional"),
        ("working", True, "high", 3, 0, "met"),
        ("advanced", False, "low", 5, -1, "met"),
    ],
)
def test_comparison(level, required, importance, current, expected, priority):
    item = RequirementRead.model_validate(
        dict(
            skill=dict(id="sql", name="SQL", category="Data", description="Query data"),
            proficiency_level=level,
            importance=importance,
            is_required=required,
        )
    )
    result = compare(item, current)
    assert result.gap == expected
    assert result.priority == priority
    assert result.reason and result == compare(item, current)


@pytest.mark.parametrize("invalid", [0, 6, -1, False, True, 2.5, "3", [], {}])
def test_invalid_level(invalid):
    with TestClient(create_app(Settings())) as client:
        response = client.put(SQL, json={"level": invalid, "expected_version": 0})
        assert response.status_code == 422
        assert "level" in response.json()["detail"]


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"level": 2},
        {"expected_version": 0},
        {"level": 1, "expected_version": -1},
        {"level": 1, "expected_version": True},
        {"level": 2, "expected_version": 0, "source": "assessment"},
    ],
)
def test_invalid_fields(body):
    with TestClient(create_app(Settings())) as client:
        assert client.put(SQL, json=body).status_code == 422


def test_change_appends_a_new_revision_without_mutating_previous(monkeypatch):
    session = MagicMock()
    previous = SkillReport(skill_id="sql", source="self_report", version=3, level=2)
    session.scalar.return_value = previous
    monkeypatch.setattr(profile, "read_profile", MagicMock())
    profile.save_report(session, "sql", ReportWrite(level=2, expected_version=3))
    session.add.assert_not_called()
    profile.save_report(session, "sql", ReportWrite(level=4, expected_version=3))
    added = session.add.call_args.args[0]
    assert (added.version, added.level, added.source) == (4, 4, "self_report")
    assert (previous.version, previous.level) == (3, 2)


def skill(response, key="sql"):
    assert response.status_code == 200
    return next(row for row in response.json()["skills"] if row["skill"]["id"] == key)


@pytest.mark.integration
def test_profile_lifecycle(database):
    with TestClient(create_app(database)) as client:
        assert client.get(GAPS).status_code == 404
        assert client.get(URL + "/skills/absent/history").status_code == 404
        assert (
            client.put(URL + "/skills/absent", json={"level": 3, "expected_version": 0}).status_code
            == 404
        )
        assert client.get(SQL + "/history").json() == []
        original = skill(client.get(URL))
        assert original["comparison"] is None and original["current_level"] is None
        assert original["version"] == 0 and original["created_at"] is None
        goal = client.post(
            GOALS,
            json={
                "title": "Learn data",
                "target_role": "Custom",
                "weekly_hours": 5,
                "target_date": (date.today() + timedelta(days=60)).isoformat(),
            },
        ).json()
        path = GOALS + "/" + goal["id"]
        assert client.get(GAPS).status_code == 404
        assert client.patch(path, json={"target_role_id": "backend"}).status_code == 200
        response = client.get(GAPS)
        assert response.json()["target_role"]["id"] == "backend"
        assert len(response.json()["skills"]) == 5
        unknown = skill(response)
        assert unknown["comparison"]["gap"] is None
        assert unknown["comparison"]["priority"] == "unassessed"
        assert unknown["evidence_source"] is None
        first = skill(client.put(SQL, json={"level": 1, "expected_version": 0}))
        assert first["created_at"] == first["updated_at"] and first["created_at"]
        assert first["evidence_source"] == "self_report"
        assert first["comparison"]["priority"] == "high"
        assert first["comparison"]["gap"] == 2
        assert client.put(SQL, json={"level": 5, "expected_version": 0}).status_code == 409
        assert skill(client.put(SQL, json={"level": 1, "expected_version": 1})) == first

    with TestClient(create_app(database)) as client:
        assert skill(client.get(GAPS)) == first
        second = skill(client.put(SQL, json={"level": 5, "expected_version": 1}))
        assert second["created_at"] == first["created_at"]
        assert second["updated_at"] > first["updated_at"]
        assert second["comparison"]["gap"] == -2
        assert (
            client.patch(path, json={"target_role_id": "data", "status": "paused"}).status_code
            == 200
        )
        assert skill(client.get(GAPS))["current_level"] == 5
        assert len(client.get(GAPS).json()["skills"]) == 4
        cleared = skill(client.put(SQL, json={"level": None, "expected_version": 2}))
        assert cleared["evidence_source"] is None and cleared["comparison"]["gap"] is None
        rows = client.get(SQL + "/history").json()
        assert [(r["version"], r["level"]) for r in rows] == [(3, None), (2, 5), (1, 1)]
        assert all(r["source"] == "self_report" and r["recorded_at"] for r in rows)
        assert client.patch(path, json={"status": "archived"}).status_code == 200
        assert client.get(GAPS).status_code == 404
        assert client.get(URL).json()["target_role"] is None
        assert client.get(SQL + "/history").json() == rows


@pytest.mark.integration
def test_first_write_conflict(database):
    path = URL + "/skills/css"
    with TestClient(create_app(database)) as client:

        def save(level):
            return client.put(path, json={"level": level, "expected_version": 0}).status_code

        with ThreadPoolExecutor(2) as workers:
            assert sorted(workers.map(save, [2, 3])) == [200, 409]
        assert len(client.get(path + "/history").json()) == 1


@pytest.mark.integration
def test_constraints_and_history_permissions(database):
    engine = runtime_engine(database.database_url)
    sample = dict(skill_id="http", source="self_report", version=1, level=3)
    try:
        for change, code in [
            ({"skill_id": "missing"}, "23503"),
            ({"level": 0}, "23514"),
            ({"level": 6}, "23514"),
            ({"version": 0}, "23514"),
            ({"source": "practice"}, "23514"),
            ({}, "23505"),
        ]:
            with pytest.raises(IntegrityError) as error, engine.begin() as conn:
                conn.execute(insert(SkillReport).values(**sample))
                conn.execute(insert(SkillReport).values(**(sample | change)))
            assert error.value.orig.sqlstate == code
        for sql in (
            "UPDATE trajectory.skill_reports SET level=1 WHERE false",
            "DELETE FROM trajectory.skill_reports WHERE false",
        ):
            with pytest.raises(ProgrammingError) as denied, engine.begin() as conn:
                conn.execute(text(sql))
            assert denied.value.orig.sqlstate == "42501"
    finally:
        engine.dispose()


@pytest.mark.integration
def test_rollback_after_flush(database, monkeypatch):
    def fail(session):
        assert len(profile.history(session, "testing")) == 1
        raise RuntimeError("failed after insertion")

    monkeypatch.setattr(profile, "read_profile", fail)
    engine = runtime_engine(database.database_url)
    try:
        with session_factory(engine)() as session:
            with pytest.raises(RuntimeError, match="after insertion"):
                profile.save_report(session, "testing", ReportWrite(level=2, expected_version=0))
            assert profile.history(session, "testing") == []
    finally:
        engine.dispose()
