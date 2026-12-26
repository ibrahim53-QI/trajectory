from sqlalchemy import Connection, create_engine
from sqlalchemy.pool import NullPool

from alembic import context
from app.core.config import AdminSettings
from app.database.base import Base
from app.models import catalog, profile  # noqa: F401 -- register tables
from app.models.goal import CareerGoal  # noqa: F401 -- register table on Base.metadata


def migrate(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        version_table_schema="public",
        include_schemas=True,
        include_name=lambda name, kind, parents: kind != "schema" or name == Base.metadata.schema,
    )
    with context.begin_transaction():
        context.run_migrations()


# Integration tests supply an already connected disposable database.
if "connection" in context.config.attributes:
    migrate(context.config.attributes["connection"])
else:
    # The owner can share the schema's name. Keep that schema explicit in reflection.
    engine = create_engine(
        AdminSettings().admin_url,
        poolclass=NullPool,
        connect_args={"connect_timeout": 5, "options": "-c search_path=public"},
    )
    with engine.connect() as connection:
        migrate(connection)
