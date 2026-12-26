from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class CareerGoal(Base):
    __tablename__ = "career_goals"
    __table_args__ = (
        CheckConstraint("deleted_at IS NULL OR status = 'archived'", name="deleted_goal_closed"),
        CheckConstraint("title ~ '[^[:space:]]'", name="goal_title_present"),
        CheckConstraint("target_role ~ '[^[:space:]]'", name="goal_role_present"),
        CheckConstraint(
            "weekly_hours BETWEEN 0.5 AND 168 AND weekly_hours * 2 = trunc(weekly_hours * 2)",
            name="goal_hours_valid",
        ),
        CheckConstraint(
            "status IN ('active', 'paused', 'completed', 'archived')", name="goal_status_valid"
        ),
        Index(
            "uq_one_open_goal",
            text("(1)"),
            unique=True,
            postgresql_where=text("status IN ('active', 'paused')"),
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(120))
    target_role: Mapped[str] = mapped_column(String(100))
    target_role_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("trajectory.career_roles.id", name="goal_role"), index=True
    )
    weekly_hours: Mapped[float]
    target_date: Mapped[date]
    description: Mapped[str | None] = mapped_column(String(2000))
    status: Mapped[str] = mapped_column(String(12), server_default="active")
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
