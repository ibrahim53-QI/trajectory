"""Append-only proficiency revisions for existing catalog skills."""

import sqlalchemy as sa

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "skill_reports",
        sa.Column(
            "skill_id", sa.String(64), sa.ForeignKey("trajectory.skills.id"), primary_key=True
        ),
        sa.Column("source", sa.String(24), primary_key=True),
        sa.Column("version", sa.Integer(), primary_key=True),
        sa.Column("level", sa.SmallInteger(), nullable=True),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.clock_timestamp(),
        ),
        sa.CheckConstraint("version > 0", name="report_version_positive"),
        sa.CheckConstraint("level BETWEEN 1 AND 5", name="report_level_valid"),
        sa.CheckConstraint("source = 'self_report'", name="report_source_valid"),
        schema="trajectory",
    )


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT EXISTS (SELECT FROM trajectory.skill_reports)")):
        raise RuntimeError("Downgrade would discard personal proficiency history.")
    op.drop_table("skill_reports", schema="trajectory")
