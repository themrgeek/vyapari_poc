from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.matchmaking import MatchmakingResponse
from app.services import user_service
from app.services.vector_store import get_vector_store

router = APIRouter(prefix="/matchmaking", tags=["matchmaking"])


@router.get("/find/{user_id}", response_model=MatchmakingResponse)
async def find_matches(
    user_id: str,
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    results = get_vector_store().find_matches(
        user_id=user.id,
        user_type=user.user_type,
        company_name=user.company_name,
        description=user.description,
        limit=limit,
    )
    return MatchmakingResponse(query_user_id=user_id, results=results)
