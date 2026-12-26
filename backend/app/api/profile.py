from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.schemas.profile import ProfileRead, ReportRead, ReportWrite
from app.services import profile

router = APIRouter(prefix="/api/v1/profile", tags=["personal skills"])
Database = Annotated[Session, Depends(get_session)]
SkillKey = Annotated[str, Path(pattern=r"^[a-z0-9-]{1,64}$")]


@router.get("")
def get_profile(session: Database) -> ProfileRead:
    return profile.read_profile(session)


@router.get("/target/gaps")
def get_target_gaps(session: Database) -> ProfileRead:
    return profile.read_profile(session, target_only=True)


@router.put("/skills/{skill_id}")
def set_level(skill_id: SkillKey, data: ReportWrite, session: Database) -> ProfileRead:
    return profile.save_report(session, skill_id, data)


@router.get("/skills/{skill_id}/history")
def get_history(skill_id: SkillKey, session: Database) -> list[ReportRead]:
    return profile.history(session, skill_id)
