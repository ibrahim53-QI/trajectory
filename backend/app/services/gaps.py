"""Transparent comparisons against curated expectations, never a competence score."""

from app.schemas.catalog import RequirementRead
from app.schemas.profile import GapRead, Priority

TARGETS = {"foundation": 2, "working": 3, "advanced": 4}


def compare(requirement: RequirementRead, current: int | None) -> GapRead:
    target = TARGETS[requirement.proficiency_level]
    gap = None if current is None else target - current
    priority: Priority
    if gap is None:
        priority = "unassessed"
        reason = (
            "Report a level to compare this skill."
            if requirement.is_required
            else "Optional skill. Report a level if useful."
        )
    elif gap <= 0:
        priority = "met"
        reason = "Your self-report meets or exceeds this example target."
    elif not requirement.is_required:
        priority = "optional"
        reason = "This skill is optional, so a shortfall does not count as a required gap."
    else:
        priority = requirement.importance
        reason = f"Below target on a required skill of {priority} importance."
    return GapRead(
        required_level=target,
        is_required=requirement.is_required,
        importance=requirement.importance,
        gap=gap,
        priority=priority,
        reason=reason,
    )
