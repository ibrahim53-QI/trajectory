from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.schemas.goal import GoalCreate, GoalRead, GoalUpdate
from app.services import goals

router = APIRouter(prefix="/api/v1/goals", tags=["goals"])
Database = Annotated[Session, Depends(get_session)]


@router.get("")
def list_goals(session: Database) -> list[GoalRead]:
    return goals.list_goals(session)


@router.get("/current")
def current_goal(session: Database) -> GoalRead:
    return goals.get_goal(session)


@router.get("/{goal_id}")
def get_goal(goal_id: UUID, session: Database) -> GoalRead:
    return goals.get_goal(session, goal_id)


@router.post("", status_code=201)
def create_goal(data: GoalCreate, session: Database) -> GoalRead:
    return goals.create_goal(session, data)


@router.patch("/{goal_id}")
def update_goal(goal_id: UUID, data: GoalUpdate, session: Database) -> GoalRead:
    return goals.update_goal(session, goal_id, data)


@router.delete("/{goal_id}", status_code=204)
def delete_goal(goal_id: UUID, session: Database) -> None:
    goals.delete_goal(session, goal_id)
