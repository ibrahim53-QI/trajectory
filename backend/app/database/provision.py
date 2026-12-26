"""Provision a local runtime login after Alembic has created the schema."""

import psycopg
from psycopg import sql

from app.core.config import AdminSettings
from app.database.session import runtime_engine


def provision(settings: AdminSettings, *, require_new: bool = False) -> None:
    user = settings.app_db_user
    role = sql.Identifier(user)
    with psycopg.connect(
        **settings.admin_url.translate_connect_args(database="dbname", username="user"),
        connect_timeout=5,
    ) as db:
        exists = db.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (user,)).fetchone()
        if exists:
            if require_new:
                raise RuntimeError("Expected an unused test login")
            # Verify credentials and privileges before reusing an existing login.
            # Never rotate an existing password as a side effect of setup.
            engine = runtime_engine(settings.database_url)
            try:
                with engine.connect():
                    pass
            finally:
                engine.dispose()
        else:
            # Send a SCRAM verifier instead of embedding the password in role DDL.
            verifier = db.pgconn.encrypt_password(
                settings.app_db_password.get_secret_value().encode(),
                user.encode(),
                b"scram-sha-256",
            ).decode()
            db.execute(
                sql.SQL(
                    "CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                    "NOREPLICATION NOBYPASSRLS PASSWORD {}"
                ).format(role, sql.Literal(verifier))
            )

        db.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public")
        db.execute(
            sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                sql.Identifier(settings.postgres_db), role
            )
        )
        db.execute(sql.SQL("GRANT USAGE ON SCHEMA trajectory TO {}").format(role))
        for objects, permissions in (
            ("TABLES", "SELECT, INSERT, UPDATE, DELETE"),
            ("SEQUENCES", "USAGE, SELECT"),
        ):
            db.execute(
                sql.SQL(
                    f"GRANT {permissions} ON ALL {objects} IN SCHEMA trajectory TO {{}}"
                ).format(role)
            )
            db.execute(
                sql.SQL(
                    f"ALTER DEFAULT PRIVILEGES IN SCHEMA trajectory "
                    f"GRANT {permissions} ON {objects} TO {{}}"
                ).format(role)
            )
        # Historical proficiency revisions are append-only for the API login.
        if db.execute("SELECT to_regclass('trajectory.skill_reports')").fetchone()[0]:
            db.execute(
                sql.SQL("REVOKE UPDATE, DELETE ON trajectory.skill_reports FROM {}").format(role)
            )


if __name__ == "__main__":
    provision(AdminSettings())
    print("Application role and pgvector provisioned.")
