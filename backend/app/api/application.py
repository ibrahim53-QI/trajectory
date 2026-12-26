from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.database.session import get_session, runtime_engine, session_factory


def create_app(settings: Settings) -> FastAPI:
    engine = runtime_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        version="0.1.0",
        description="Personal career intelligence and development system",
        lifespan=lifespan,
    )
    app.state.session_factory = session_factory(engine)

    @app.exception_handler(SQLAlchemyError)
    async def unavailable(_, exc: SQLAlchemyError):
        return JSONResponse({"detail": "Database unavailable"}, status_code=503)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin).removesuffix("/") for origin in settings.cors_origins],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "trajectory-api"}

    @app.get("/ready", tags=["system"])
    def ready(session: Annotated[Session, Depends(get_session)]) -> dict[str, str]:
        if not session.scalar(text("SELECT has_schema_privilege('trajectory', 'USAGE')")):
            raise HTTPException(status_code=503, detail="Database unavailable")
        return {"status": "ready"}

    return app
