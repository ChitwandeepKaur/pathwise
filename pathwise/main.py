from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from pathwise.db import create_db_engine, init_db
from pathwise.progress import router as progress_router
from pathwise.recommendation_api import router as recommendation_router
from pathwise.availability_api import router as availability_router
from pathwise.scheduling_api import router as scheduling_router
from pathwise.dashboard import router as dashboard_router

def create_app(database_url: str = "sqlite:///pathwise.db") -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        engine = create_db_engine(database_url)
        try:
            init_db(engine)
            application.state.db_engine = engine
            yield
        finally:
            engine.dispose()

    application = FastAPI(title="Pathwise", lifespan=lifespan)
    application.include_router(progress_router)
    application.include_router(recommendation_router)
    application.include_router(availability_router)
    application.include_router(scheduling_router)
    application.include_router(dashboard_router)

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()