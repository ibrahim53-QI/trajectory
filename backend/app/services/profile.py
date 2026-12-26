from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, aliased

from app.models.catalog import CareerRole, Skill
from app.models.goal import CareerGoal
from app.models.profile import SkillReport
from app.schemas.profile import ProfileRead, ProfileSkill, ReportRead, ReportWrite
from app.services import catalog
from app.services.gaps import compare
from app.services.goals import visible

SELF_REPORT = "self_report"


class ReportConflict(Exception):
    pass


def read_profile(session: Session, *, target_only: bool = False) -> ProfileRead:
    goal = session.scalar(visible.where(CareerGoal.status.in_(("active", "paused"))))
    target_id = goal.target_role_id if goal else None
    if target_only and not target_id:
        raise catalog.CatalogMissing("Link a catalog role to an active or paused goal first.")

    role = catalog.definition(session, CareerRole, target_id) if target_id else None
    requirements = catalog.requirements(session, target_id) if target_id else []
    by_skill = {item.skill.id: item for item in requirements}
    skills = (
        [item.skill for item in requirements]
        if target_only
        else catalog.definitions(session, Skill)
    )

    # Rank by revision, not wall-clock time. Keep the original creation time
    # when a skill is reset to unknown and later rated again.
    ranked = (
        select(
            SkillReport,
            func.first_value(SkillReport.recorded_at)
            .over(partition_by=SkillReport.skill_id, order_by=SkillReport.version)
            .label("created_at"),
            func.row_number()
            .over(partition_by=SkillReport.skill_id, order_by=SkillReport.version.desc())
            .label("position"),
        )
        .where(SkillReport.source == SELF_REPORT)
        .subquery()
    )
    query = select(aliased(SkillReport, ranked), ranked.c.created_at).where(ranked.c.position == 1)
    latest = {row.skill_id: (row, created) for row, created in session.execute(query)}
    result = []
    for skill in skills:
        report, created = latest.get(skill.id, (None, None))
        current = report.level if report else None
        requirement = by_skill.get(skill.id)
        result.append(
            ProfileSkill(
                skill=skill,
                version=report.version if report else 0,
                current_level=current,
                evidence_source=report.source if current is not None else None,
                created_at=created,
                updated_at=report.recorded_at if report else None,
                comparison=compare(requirement, current) if requirement else None,
            )
        )
    return ProfileRead(target_role=role, skills=result)


def _history(skill_id: str) -> Select[tuple[SkillReport]]:
    return (
        select(SkillReport)
        .filter_by(skill_id=skill_id, source=SELF_REPORT)
        .order_by(SkillReport.version.desc())
    )


def history(session: Session, skill_id: str) -> list[ReportRead]:
    catalog.definition(session, Skill, skill_id)
    return [ReportRead.model_validate(row) for row in session.scalars(_history(skill_id))]


def save_report(session: Session, skill_id: str, data: ReportWrite) -> ProfileRead:
    with session.begin():
        # The parent exists even before the first report. Serialize competing
        # writers here so neither can silently replace another tab's revision.
        if session.get(Skill, skill_id, with_for_update=True) is None:
            raise catalog.CatalogMissing("Skill not found.")
        latest = session.scalar(_history(skill_id).limit(1))
        version = latest.version if latest else 0
        current = latest.level if latest else None
        if data.expected_version != version:
            raise ReportConflict
        if current != data.level:
            session.add(
                SkillReport(
                    skill_id=skill_id, source=SELF_REPORT, level=data.level, version=version + 1
                )
            )
            session.flush()
        return read_profile(session)
