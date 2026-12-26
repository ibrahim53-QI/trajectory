from collections.abc import Iterator

from fastapi import Request
from sqlalchemy import URL, Engine, create_engine, event
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import Session, sessionmaker


def runtime_engine(url: URL) -> Engine:
    engine = create_engine(
        url,
        pool_pre_ping=True,
        pool_timeout=5,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=10000"},
        hide_parameters=True,
    )

    @event.listens_for(engine, "connect")
    def check_role(connection, _record) -> None:
        # Fail closed even when the runtime environment points at the bootstrap login.
        with connection.cursor() as cursor:
            cursor.execute(
                """SELECT rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication
                          OR rolbypassrls OR has_database_privilege(current_database(), 'CREATE')
                          OR has_schema_privilege('public', 'CREATE')
                          OR coalesce(has_schema_privilege(to_regnamespace('trajectory'),
                                                           'CREATE'), false)
                   FROM pg_roles WHERE rolname = current_user"""
            )
            privileged = cursor.fetchone()[0]
        connection.rollback()
        if privileged:
            raise InvalidRequestError("Refusing privileged PostgreSQL runtime role")

    return engine


def session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, close_resets_only=False)


def get_session(request: Request) -> Iterator[Session]:
    """One session per request. Services own commits via 'with session.begin()'."""
    with request.app.state.session_factory() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        # Session.close() rolls back any remaining uncommitted work.
