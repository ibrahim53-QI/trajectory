from datetime import date, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert, select
from sqlalchemy.exc import IntegrityError

from app.api.application import create_app
from app.core.config import Settings
from app.database.session import runtime_engine, session_factory
from app.models.goal import CareerGoal

URL = "/api/v1/goals"
GOAL = {
    "title": "  Build reliable APIs  ",
    "target_role": "Backend engineer",
    "weekly_hours": 7.5,
    "target_date": (date.today() + timedelta(days=90)).isoformat(),
    "description": "A practical portfolio",
}


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "   "},
        {"target_role": ""},
        {"title": "x" * 121},
        {"description": "a" * 2001},
        {"weekly_hours": 0},
        {"weekly_hours": -1},
        {"weekly_hours": 169},
        {"weekly_hours": 1.25},
        {"weekly_hours": True},
        {"target_date": "2030-02-30"},
        {"target_date": date.today().isoformat()},
        {"target_date": "2000-01-01"},
        {"target_date": 2000000000},
        {"status": "archived"},
        {"unknown": "hidden"},
    ],
)
def test_invalid_create(changes):
    with TestClient(create_app(Settings())) as client:
        response = client.post(URL, json=GOAL | changes)
        assert response.status_code == 422
        assert isinstance(response.json()["detail"], str)


@pytest.mark.parametrize(
    "changes", [{}, {"title": None}, {"status": "unknown"}, {"status": None}, {"weekly_hours": 0}]
)
def test_invalid_patch(changes):
    with TestClient(create_app(Settings())) as client:
        assert client.patch(f"{URL}/{uuid4()}", json=changes).status_code == 422


@pytest.mark.parametrize("missing", ["title", "target_role", "weekly_hours", "target_date"])
def test_required_create_field(missing):
    with TestClient(create_app(Settings())) as client:
        fields = {key: value for key, value in GOAL.items() if key != missing}
        assert client.post(URL, json=fields).status_code == 422


@pytest.mark.integration
def test_goal_lifecycle_and_persistence(database):
    with TestClient(create_app(database)) as client:
        assert client.get(f"{URL}/current").status_code == 404
        missing = f"{URL}/{uuid4()}"
        assert client.get(missing).status_code == 404
        assert client.patch(missing, json={"title": "New"}).status_code == 404
        response = client.post(URL, json=GOAL)
        assert response.status_code == 201
        goal = response.json()
        assert goal["status"] == "active" and goal["title"] == GOAL["title"].strip()
        path = f"{URL}/{goal['id']}"
        assert client.post(URL, json=GOAL).status_code == 409
        assert client.get(path).json() == goal
        changes = {
            "title": "New focus",
            "target_role": "Developer",
            "weekly_hours": 10,
            "target_date": (date.today() + timedelta(days=180)).isoformat(),
            "description": None,
            "status": "paused",
        }
        edited = client.patch(path, json=changes)
        assert edited.status_code == 200
        assert changes.items() <= edited.json().items()
        assert client.post(URL, json=GOAL).status_code == 409
        assert client.patch(path, json={"status": "completed", "title": "Lost"}).status_code == 409

    # A different application and connection pool must see only committed edits.
    with TestClient(create_app(database)) as client:
        assert client.get(f"{URL}/current").json() == edited.json()
        for status in ("active", "completed", "archived"):
            updated = client.patch(path, json={"status": status})
            assert updated.json()["status"] == status
            assert updated.json()["title"] == "New focus"
        assert client.patch(path, json={"status": "active"}).status_code == 409
        assert client.patch(path, json={"title": "Overwrite"}).status_code == 409
        new = client.post(URL, json=GOAL)
        assert new.status_code == 201
        assert client.get(f"{URL}/current").json() == new.json()
        assert client.get(path).json()["status"] == "archived"
        assert client.get(URL).json() == [new.json(), updated.json()]
        newest = f"{URL}/{new.json()['id']}"
        assert client.delete(newest).status_code == 204
        assert client.get(newest).status_code == 404
        assert client.delete(newest).status_code == 404
        assert client.patch(newest, json={"title": "Hidden"}).status_code == 404
        assert client.get(f"{URL}/current").json() == updated.json()
        assert client.delete(path).status_code == 204
        assert client.get(URL).json() == []
        assert client.get(f"{URL}/current").status_code == 404
        assert client.post(URL, json=GOAL).status_code == 201


@pytest.mark.integration
def test_database_checks_and_rollback(database):
    engine = runtime_engine(database.database_url)
    sample = GOAL | {"target_date": date.today() + timedelta(days=30), "status": "archived"}
    try:
        with session_factory(engine)() as session:
            for invalid in (
                {"title": " "},
                {"target_role": ""},
                {"weekly_hours": 0},
                {"weekly_hours": 1.25},
                {"status": "bad"},
            ):
                first = uuid4()
                with pytest.raises(IntegrityError) as rejected, session.begin():
                    session.execute(insert(CareerGoal).values(**sample, id=first))
                    session.execute(insert(CareerGoal).values(**(sample | invalid)))
                assert rejected.value.orig.sqlstate == "23514"
                with session.begin():
                    assert session.scalar(select(CareerGoal).filter_by(id=first)) is None
    finally:
        engine.dispose()
