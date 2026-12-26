"""Curated examples for exploration. No external market or learner evidence."""

import sqlalchemy as sa

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

ROLES = [
    (
        "backend",
        "Backend Engineer",
        "Software",
        "Build services that validate requests, store data and handle failures.",
    ),
    (
        "frontend",
        "Frontend Engineer",
        "Software",
        "Build accessible interfaces that respond to user input and API changes.",
    ),
    (
        "data",
        "Data Analyst",
        "Data",
        "Turn raw records into reproducible analyses and explain the limits of the findings.",
    ),
    (
        "ml",
        "Machine Learning Engineer",
        "AI",
        "Train and evaluate models, then integrate predictions into applications.",
    ),
]

SKILLS = [
    (
        "python",
        "Python",
        "Programming",
        "Write functions, handle exceptions and structure a small package.",
    ),
    ("sql", "SQL", "Data", "Join tables, filter rows and check aggregates against source records."),
    ("http", "HTTP APIs", "Web", "Use methods, status codes and JSON contracts to exchange data."),
    (
        "testing",
        "Automated testing",
        "Engineering",
        "Test expected outcomes, edge cases and failure paths.",
    ),
    ("typescript", "TypeScript", "Programming", "Model application state and narrow types safely."),
    (
        "accessibility",
        "Web accessibility",
        "Web",
        "Build semantic forms and check keyboard navigation and focus.",
    ),
    ("css", "Responsive CSS", "Web", "Adapt layouts to different screen sizes and text lengths."),
    (
        "statistics",
        "Statistics",
        "Data",
        "Interpret distributions, sampling effects and uncertainty.",
    ),
    (
        "visualization",
        "Data visualization",
        "Data",
        "Choose charts and scales that make comparisons clear.",
    ),
    (
        "evaluation",
        "Model evaluation",
        "AI",
        "Separate training and validation data, compare baselines and inspect errors.",
    ),
]

# Role, skill, relative priority, suggested practice level, required in this example.
REQUIREMENTS = [
    ("backend", "http", "high", "working", True),
    ("backend", "python", "high", "working", True),
    ("backend", "sql", "high", "working", True),
    ("backend", "testing", "medium", "foundation", True),
    ("backend", "typescript", "low", "foundation", False),
    ("frontend", "typescript", "high", "working", True),
    ("frontend", "css", "high", "working", True),
    ("frontend", "accessibility", "high", "foundation", True),
    ("frontend", "http", "medium", "foundation", True),
    ("frontend", "testing", "medium", "foundation", False),
    ("data", "sql", "high", "working", True),
    ("data", "statistics", "high", "working", True),
    ("data", "visualization", "high", "working", True),
    ("data", "python", "medium", "foundation", False),
    ("ml", "python", "high", "working", True),
    ("ml", "evaluation", "high", "working", True),
    ("ml", "statistics", "high", "working", True),
    ("ml", "sql", "medium", "foundation", True),
    ("ml", "http", "medium", "foundation", False),
]


def upgrade() -> None:
    for name, rows in (("career_roles", ROLES), ("skills", SKILLS)):
        table = op.create_table(
            name,
            sa.Column("id", sa.String(64), primary_key=True),
            sa.Column("name", sa.String(100), nullable=False, unique=True),
            sa.Column("category", sa.String(64), nullable=False),
            sa.Column("description", sa.String(), nullable=False),
            schema="trajectory",
        )
        op.bulk_insert(table, [dict(zip(table.c.keys(), row, strict=True)) for row in rows])

    requirements = op.create_table(
        "role_skill_requirements",
        sa.Column(
            "role_id", sa.String(64), sa.ForeignKey("trajectory.career_roles.id"), primary_key=True
        ),
        sa.Column(
            "skill_id", sa.String(64), sa.ForeignKey("trajectory.skills.id"), primary_key=True
        ),
        sa.Column("importance", sa.String(8), nullable=False),
        sa.Column("proficiency_level", sa.String(16), nullable=False),
        sa.Column("is_required", sa.Boolean(), nullable=False),
        sa.CheckConstraint("importance IN ('high', 'medium', 'low')", name="valid_importance"),
        sa.CheckConstraint(
            "proficiency_level IN ('foundation', 'working', 'advanced')", name="valid_level"
        ),
        schema="trajectory",
    )
    op.create_index(
        "ix_trajectory_role_skill_requirements_skill_id",
        "role_skill_requirements",
        ["skill_id"],
        schema="trajectory",
    )
    op.bulk_insert(
        requirements, [dict(zip(requirements.c.keys(), row, strict=True)) for row in REQUIREMENTS]
    )
    op.add_column("career_goals", sa.Column("target_role_id", sa.String(64)), schema="trajectory")
    op.create_foreign_key(
        "goal_role",
        "career_goals",
        "career_roles",
        ["target_role_id"],
        ["id"],
        source_schema="trajectory",
        referent_schema="trajectory",
    )
    op.create_index(
        "ix_trajectory_career_goals_target_role_id",
        "career_goals",
        ["target_role_id"],
        schema="trajectory",
    )


def downgrade() -> None:
    if op.get_bind().scalar(
        sa.text(
            "SELECT EXISTS (SELECT FROM trajectory.career_goals WHERE target_role_id IS NOT NULL)"
        )
    ):
        raise RuntimeError("Downgrade would discard saved role links.")
    op.drop_column("career_goals", "target_role_id", schema="trajectory")
    for name in ("role_skill_requirements", "skills", "career_roles"):
        op.drop_table(name, schema="trajectory")
