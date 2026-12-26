from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.catalog import router as catalog_router
from app.api.goals import router as goals_router
from app.api.profile import router as profile_router
from app.core.config import Settings
from app.database.session import get_session, runtime_engine, session_factory
from app.models.catalog import CareerRole, RoleSkillRequirement, Skill
from app.models.goal import CareerGoal
from app.models.profile import SkillReport
from app.services.catalog import CatalogMissing
from app.services.goals import GoalConflict, GoalMissing
from app.services.profile import ReportConflict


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
    app.include_router(goals_router)
    app.include_router(catalog_router)
    app.include_router(profile_router)

    @app.exception_handler(ReportConflict)
    async def report_conflict(_, exc: ReportConflict):
        return JSONResponse(
            {"detail": "This skill changed elsewhere. Reload the profile before saving."},
            status_code=409,
        )

    @app.exception_handler(CatalogMissing)
    async def missing_definition(_, exc: CatalogMissing):
        return JSONResponse({"detail": str(exc)}, status_code=404)

    @app.exception_handler(GoalMissing)
    async def missing(_, exc: GoalMissing):
        return JSONResponse({"detail": "Career goal not found."}, status_code=404)

    @app.exception_handler(GoalConflict)
    async def conflict(_, exc: GoalConflict):
        return JSONResponse({"detail": str(exc)}, status_code=409)

    @app.exception_handler(RequestValidationError)
    async def invalid(_, exc: RequestValidationError):
        error = exc.errors()[0]
        field = str(error["loc"][-1]).replace("_", " ")
        return JSONResponse({"detail": f"{field}: {error['msg']}"}, status_code=422)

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
        # Check table access and mapped columns even in an empty workspace.
        for model in (CareerGoal, CareerRole, Skill, RoleSkillRequirement, SkillReport):
            session.execute(select(model).limit(0))
        return {"status": "ready"}

    return app
