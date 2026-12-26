from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Definition:
    # Stable slugs make curated entries addressable across installations.
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    category: Mapped[str] = mapped_column(String(64))
    description: Mapped[str]


class CareerRole(Definition, Base):
    __tablename__ = "career_roles"

    requirements: Mapped[list["RoleSkillRequirement"]] = relationship(back_populates="role")


class Skill(Definition, Base):
    __tablename__ = "skills"


class RoleSkillRequirement(Base):
    __tablename__ = "role_skill_requirements"
    __table_args__ = (
        CheckConstraint("importance IN ('high', 'medium', 'low')", name="valid_importance"),
        CheckConstraint(
            "proficiency_level IN ('foundation', 'working', 'advanced')", name="valid_level"
        ),
    )

    role_id: Mapped[str] = mapped_column(ForeignKey("trajectory.career_roles.id"), primary_key=True)
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("trajectory.skills.id"), primary_key=True, index=True
    )
    importance: Mapped[str] = mapped_column(String(8))
    proficiency_level: Mapped[str] = mapped_column(String(16))
    is_required: Mapped[bool]
    role: Mapped[CareerRole] = relationship(back_populates="requirements")
    skill: Mapped[Skill] = relationship()
