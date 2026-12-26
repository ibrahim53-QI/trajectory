from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.catalog import CareerRole
from app.models.goal import CareerGoal
from app.schemas.goal import GoalCreate, GoalRead, GoalUpdate
from app.services.catalog import definition

TRANSITIONS = {
    "active": {"paused", "completed", "archived"},
    "paused": {"active", "archived"},
    "completed": {"archived"},
    "archived": set(),
}


class GoalMissing(Exception):
    pass


class GoalConflict(Exception):
    pass


visible = select(CareerGoal).where(CareerGoal.deleted_at.is_(None))
latest = visible.order_by(
    CareerGoal.status.in_(("active", "paused")).desc(), CareerGoal.created_at.desc(), CareerGoal.id
)


def list_goals(session: Session) -> list[GoalRead]:
    return [GoalRead.model_validate(goal) for goal in session.scalars(latest)]


def get_goal(session: Session, goal_id: UUID | None = None) -> GoalRead:
    query = latest.limit(1) if goal_id is None else visible.filter_by(id=goal_id)
    goal = session.scalar(query)
    if goal is None:
        raise GoalMissing
    return GoalRead.model_validate(goal)


def _locked_goal(session: Session, goal_id: UUID) -> CareerGoal:
    goal = session.scalar(visible.filter_by(id=goal_id).with_for_update())
    if goal is None:
        raise GoalMissing
    return goal


def delete_goal(session: Session, goal_id: UUID) -> None:
    with session.begin():
        goal = _locked_goal(session, goal_id)
        goal.status = "archived"
        goal.deleted_at = datetime.now(UTC)


def _resolve_target(session: Session, data: GoalCreate | GoalUpdate) -> dict[str, object]:
    changes = data.model_dump(exclude_unset=True)
    if data.target_role_id is not None:
        role = definition(session, CareerRole, data.target_role_id)
        if data.target_role is not None and data.target_role != role.name:
            raise GoalConflict("Target role does not match the selected catalog role.")
        changes["target_role"] = role.name
    elif "target_role" in changes:
        # Free-text edits by older clients must never retain an unrelated mapping.
        changes["target_role_id"] = None
    return changes


def create_goal(session: Session, data: GoalCreate) -> GoalRead:
    try:
        with session.begin():
            goal = CareerGoal(**_resolve_target(session, data))
            session.add(goal)
            session.flush()
            return GoalRead.model_validate(goal)
    except IntegrityError as error:
        if error.orig.diag.constraint_name == "uq_one_open_goal":
            raise GoalConflict("Complete or archive your current goal first.") from error
        raise


def update_goal(session: Session, goal_id: UUID, data: GoalUpdate) -> GoalRead:
    with session.begin():
        goal = _locked_goal(session, goal_id)
        changes = _resolve_target(session, data)
        if goal.status in {"completed", "archived"} and changes.keys() - {"status"}:
            raise GoalConflict("Completed and archived goal details are read-only.")
        target = changes.get("status", goal.status)
        if target != goal.status and target not in TRANSITIONS[goal.status]:
            raise GoalConflict(f"Cannot move a {goal.status} goal to {target}.")
        for field, value in changes.items():
            setattr(goal, field, value)
        session.flush()
        return GoalRead.model_validate(goal)
