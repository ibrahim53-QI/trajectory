from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, SmallInteger, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class SkillReport(Base):
    """One immutable revision per skill and evidence source."""

    __tablename__ = "skill_reports"
    __table_args__ = (
        CheckConstraint("version > 0", name="report_version_positive"),
        CheckConstraint("level BETWEEN 1 AND 5", name="report_level_valid"),
        CheckConstraint("source = 'self_report'", name="report_source_valid"),
    )

    skill_id: Mapped[str] = mapped_column(ForeignKey("trajectory.skills.id"), primary_key=True)
    source: Mapped[str] = mapped_column(String(24), primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    level: Mapped[int | None] = mapped_column(SmallInteger)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.clock_timestamp()
    )
