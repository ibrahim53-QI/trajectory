from sqlalchemy import case, select
from sqlalchemy.orm import Session, contains_eager

from app.models.catalog import CareerRole, RoleSkillRequirement, Skill
from app.schemas.catalog import DefinitionRead, RequirementRead


class CatalogMissing(Exception):
    pass


def definitions(session: Session, model: type[CareerRole] | type[Skill]) -> list[DefinitionRead]:
    rows = session.scalars(select(model).order_by(model.name))
    return [DefinitionRead.model_validate(row) for row in rows]


def definition(session: Session, model: type[CareerRole] | type[Skill], key: str) -> DefinitionRead:
    row = session.get(model, key)
    if row is None:
        raise CatalogMissing("Role not found." if model is CareerRole else "Skill not found.")
    return DefinitionRead.model_validate(row)


def requirements(session: Session, role_id: str) -> list[RequirementRead]:
    definition(session, CareerRole, role_id)
    requirement = RoleSkillRequirement
    priority = case({"high": 1, "medium": 2, "low": 3}, value=requirement.importance)
    query = (
        select(requirement)
        .join(requirement.skill)
        .options(contains_eager(requirement.skill))
        .where(requirement.role_id == role_id)
        .order_by(requirement.is_required.desc(), priority, Skill.name)
    )
    return [RequirementRead.model_validate(row) for row in session.scalars(query)]
