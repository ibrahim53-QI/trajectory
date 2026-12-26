from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.catalog import DefinitionRead

Level = Annotated[int, Field(strict=True, ge=1, le=5)]
Source = Literal["self_report"]
Priority = Literal["unassessed", "high", "medium", "low", "optional", "met"]


class ReportWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    level: Level | None
    expected_version: int = Field(strict=True, ge=0)


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    version: int
    level: Level | None
    source: Source
    recorded_at: datetime


class GapRead(BaseModel):
    required_level: Level
    importance: Literal["high", "medium", "low"]
    is_required: bool
    gap: int | None
    priority: Priority
    reason: str


class ProfileSkill(BaseModel):
    skill: DefinitionRead
    version: int
    current_level: Level | None
    evidence_source: Source | None
    created_at: datetime | None
    updated_at: datetime | None
    comparison: GapRead | None


class ProfileRead(BaseModel):
    target_role: DefinitionRead | None
    skills: list[ProfileSkill]
