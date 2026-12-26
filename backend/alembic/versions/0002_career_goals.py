"""Persist single-workspace career goals."""

import sqlalchemy as sa

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "career_goals",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("target_role", sa.String(100), nullable=False),
        sa.Column("weekly_hours", sa.Float(), nullable=False),
        sa.Column("target_date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(2000)),
        sa.Column("status", sa.String(12), server_default="active", nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("title ~ '[^[:space:]]'", name="goal_title_present"),
        sa.CheckConstraint("target_role ~ '[^[:space:]]'", name="goal_role_present"),
        sa.CheckConstraint(
            "weekly_hours BETWEEN 0.5 AND 168 AND weekly_hours * 2 = trunc(weekly_hours * 2)",
            name="goal_hours_valid",
        ),
        sa.CheckConstraint(
            "status IN ('active', 'paused', 'completed', 'archived')", name="goal_status_valid"
        ),
        schema="trajectory",
    )
    # A constant key enforces one open goal even for simultaneous requests.
    op.create_index(
        "uq_one_open_goal",
        "career_goals",
        [sa.text("(1)")],
        schema="trajectory",
        unique=True,
        postgresql_where=sa.text("status IN ('active', 'paused')"),
    )


def downgrade() -> None:
    op.drop_table("career_goals", schema="trajectory")
