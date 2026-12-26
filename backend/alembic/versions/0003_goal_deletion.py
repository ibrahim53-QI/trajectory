"""Retain removed goals separately from visible archived goals."""

import sqlalchemy as sa

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "career_goals", sa.Column("deleted_at", sa.DateTime(timezone=True)), schema="trajectory"
    )
    op.create_check_constraint(
        "deleted_goal_closed",
        "career_goals",
        "deleted_at IS NULL OR status = 'archived'",
        schema="trajectory",
    )


def downgrade() -> None:
    if op.get_bind().scalar(
        sa.text("SELECT EXISTS (SELECT FROM trajectory.career_goals WHERE deleted_at IS NOT NULL)")
    ):
        raise RuntimeError("Downgrade would expose deleted goals.")
    op.drop_constraint("deleted_goal_closed", "career_goals", schema="trajectory")
    op.drop_column("career_goals", "deleted_at", schema="trajectory")
