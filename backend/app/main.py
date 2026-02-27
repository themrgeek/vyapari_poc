import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.db.database import create_tables

logging.basicConfig(level=logging.INFO)

from app.routers import users_router, matches_router, email_drafts_router, matchmaking_router, api_router
from app.services.vector_store import init_vector_store

import app.models  # noqa: F401  # type: ignore[reportUnusedImport]  — registers models with Base.metadata


@asynccontextmanager
async def lifespan(application: FastAPI):
    await create_tables()
    init_vector_store()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered B2B matchmaking platform — proof of concept",
    lifespan=lifespan,
)

app.include_router(users_router)
app.include_router(matches_router)
app.include_router(email_drafts_router)
app.include_router(matchmaking_router)
app.include_router(api_router)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }
