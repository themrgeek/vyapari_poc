from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.match import MatchCreate, MatchUpdate, MatchResponse
from app.services import match_service, user_service

router = APIRouter(prefix="/matches", tags=["matches"])


@router.post("/", response_model=MatchResponse, status_code=201)
async def create_match(payload: MatchCreate, db: AsyncSession = Depends(get_db)):
    buyer = await user_service.get_user(db, payload.buyer_id)
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")
    supplier = await user_service.get_user(db, payload.supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return await match_service.create_match(db, payload)


@router.get("/", response_model=list[MatchResponse])
async def list_matches(
    buyer_id: str | None = None,
    supplier_id: str | None = None,
    status: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await match_service.list_matches(
        db, buyer_id=buyer_id, supplier_id=supplier_id, status=status,
        skip=skip, limit=limit,
    )


@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(match_id: str, db: AsyncSession = Depends(get_db)):
    match = await match_service.get_match(db, match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.patch("/{match_id}", response_model=MatchResponse)
async def update_match(
    match_id: str, payload: MatchUpdate, db: AsyncSession = Depends(get_db)
):
    match = await match_service.update_match(db, match_id, payload)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.delete("/{match_id}", status_code=204)
async def delete_match(match_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await match_service.delete_match(db, match_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Match not found")
