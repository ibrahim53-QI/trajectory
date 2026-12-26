from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, insert, text
from sqlalchemy.exc import IntegrityError

from app.api.application import create_app
from app.core.config import Settings
from app.database.session import runtime_engine
from app.models.catalog import RoleSkillRequirement

API = "/api/v1"


def test_catalog_validation_and_read_only_routes():
    with TestClient(create_app(Settings())) as client:
        for path in ("/roles", "/skills"):
            assert client.post(API + path, json={}).status_code == 405
            assert client.get(API + path + "/incorrect!").status_code == 422
        assert (
            client.patch(
                API + "/goals/00000000-0000-0000-0000-000000000000", json={"target_role_id": "!"}
            ).status_code
            == 422
        )


@pytest.mark.integration
def test_readiness_requires_catalog_access(database):
    admin = create_engine(database.admin_url)
    role = admin.dialect.identifier_preparer.quote(database.app_db_user)
    try:
        with admin.begin() as conn:
            conn.execute(text(f"REVOKE SELECT ON trajectory.skills FROM {role}"))
        with TestClient(create_app(database)) as client:
            assert client.get("/health").status_code == 200
            assert client.get("/ready").status_code == 503
            assert client.get(API + "/skills").status_code == 503
            assert client.get(API + "/goals").status_code == 200
    finally:
        with admin.begin() as conn:
            conn.execute(text(f"GRANT SELECT ON trajectory.skills TO {role}"))
        admin.dispose()


@pytest.mark.integration
def test_catalog_and_role_link(database):
    goals = API + "/goals"
    with TestClient(create_app(database)) as client:
        for path in ("/roles/missing", "/roles/missing/skills", "/skills/missing"):
            assert client.get(API + path).status_code == 404

        roles = client.get(API + "/roles").json()
        skills = {row["id"]: row for row in client.get(API + "/skills").json()}
        assert {role["id"] for role in roles} >= {"backend", "frontend", "ml", "data"}
        for role in roles:
            path = API + "/roles/" + role["id"]
            assert client.get(path).json() == role
            links = client.get(path + "/skills").json()
            assert links[0]["is_required"] and links[0]["importance"] == "high"
            assert any(not row["is_required"] for row in links)
            for row in links:
                assert row["source"] == "curated_example"
                assert row["skill"] == skills[row["skill"]["id"]]
        assert client.get(API + "/skills/sql").json() == skills["sql"]

        fields = {
            "title": "Build a service",
            "target_role": "Backend Engineer",
            "target_role_id": "backend",
            "weekly_hours": 4,
            "target_date": (date.today() + timedelta(days=120)).isoformat(),
        }
        assert client.post(goals, json=fields | {"target_role_id": "missing"}).status_code == 404
        assert client.post(goals, json=fields | {"target_role_id": "data"}).status_code == 409
        goal = client.post(goals, json=fields).json()
        assert fields.items() <= goal.items()
        path = goals + "/" + goal["id"]
        assert client.patch(path, json={"target_role_id": "missing"}).status_code == 404
        assert client.get(path).json() == goal
        assert (
            client.patch(path, json={"target_role_id": "data"}).json()["target_role"]
            == "Data Analyst"
        )

    with TestClient(create_app(database)) as client:
        assert client.get(path).json()["target_role_id"] == "data"
        edited = client.patch(path, json={"target_role": "Custom role"}).json()
        assert edited["target_role_id"] is None


@pytest.mark.integration
def test_mapping_constraints(database):
    engine = runtime_engine(database.database_url)
    link = dict(
        role_id="backend",
        skill_id="sql",
        importance="high",
        proficiency_level="working",
        is_required=True,
    )
    try:
        for change, code in [
            ({}, "23505"),
            ({"skill_id": "missing"}, "23503"),
            ({"role_id": "missing"}, "23503"),
            ({"importance": "invalid"}, "23514"),
            ({"proficiency_level": "invalid"}, "23514"),
        ]:
            with pytest.raises(IntegrityError) as error, engine.begin() as conn:
                conn.execute(insert(RoleSkillRequirement).values(**(link | change)))
            assert error.value.orig.sqlstate == code
    finally:
        engine.dispose()
