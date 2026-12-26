"""Reserve a separate namespace for application data."""

from sqlalchemy.schema import CreateSchema, DropSchema

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(CreateSchema("trajectory"))


def downgrade() -> None:
    # Refuse to remove a non-empty schema. Leave public and pgvector intact.
    op.execute(DropSchema("trajectory"))
