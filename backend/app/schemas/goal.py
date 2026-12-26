from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

GoalStatus = Literal["active", "paused", "completed", "archived"]
Title = Annotated[str, StringConstraints(min_length=1, max_length=120)]
Role = Annotated[str, StringConstraints(min_length=1, max_length=100)]
Hours = Annotated[float, Field(strict=True, ge=0.5, le=168, multiple_of=0.5)]
Description = Annotated[str, StringConstraints(max_length=2000)]


class GoalInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    description: Description | None = None
    target_role_id: str | None = Field(default=None, pattern=r"^[a-z0-9-]{1,64}$")

    @field_validator("title", "target_role", "description", check_fields=False)
    @classmethod
    def valid_text(cls, value: str | None) -> str | None:
        if value and "\x00" in value:
            raise ValueError("Unsupported character")
        return value or None

    @field_validator("target_date", mode="before", check_fields=False)
    @classmethod
    def calendar_date(cls, value: object) -> object:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError("Use YYYY-MM-DD")
        return value

    @field_validator("target_date", check_fields=False)
    @classmethod
    def future_date(cls, value: date) -> date:
        if value <= date.today():
            raise ValueError("Choose a future date")
        return value


class GoalCreate(GoalInput):
    title: Title
    target_role: Role
    weekly_hours: Hours
    target_date: date


class GoalUpdate(GoalInput):
    title: Title | None = None
    target_role: Role | None = None
    weekly_hours: Hours | None = None
    target_date: date | None = None
    status: GoalStatus | None = None

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one change")
        for field in self.model_fields_set - {"description", "target_role_id"}:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class GoalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    target_role_id: str | None
    title: str
    target_role: str
    weekly_hours: float
    target_date: date
    description: str | None
    status: GoalStatus
    created_at: datetime
    updated_at: datetime
