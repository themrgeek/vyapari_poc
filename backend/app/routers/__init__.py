from app.routers.users import router as users_router
from app.routers.matches import router as matches_router
from app.routers.email_drafts import router as email_drafts_router
from app.routers.matchmaking import router as matchmaking_router
from app.routers.api import router as api_router

__all__ = [
    "users_router",
    "matches_router",
    "email_drafts_router",
    "matchmaking_router",
    "api_router",
]
