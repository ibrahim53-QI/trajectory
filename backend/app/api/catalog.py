from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.models.catalog import CareerRole, Skill
from app.schemas.catalog import DefinitionRead, RequirementRead
from app.services import catalog

router = APIRouter(prefix="/api/v1", tags=["curated examples"])
Database = Annotated[Session, Depends(get_session)]
Key = Annotated[str, Path(pattern=r"^[a-z0-9-]{1,64}$")]


@router.get("/roles")
def roles(session: Database) -> list[DefinitionRead]:
    return catalog.definitions(session, CareerRole)


@router.get("/roles/{role_id}")
def role(role_id: Key, session: Database) -> DefinitionRead:
    return catalog.definition(session, CareerRole, role_id)


@router.get("/roles/{role_id}/skills")
def role_skills(role_id: Key, session: Database) -> list[RequirementRead]:
    return catalog.requirements(session, role_id)


@router.get("/skills")
def skills(session: Database) -> list[DefinitionRead]:
    return catalog.definitions(session, Skill)


@router.get("/skills/{skill_id}")
def skill(skill_id: Key, session: Database) -> DefinitionRead:
    return catalog.definition(session, Skill, skill_id)
