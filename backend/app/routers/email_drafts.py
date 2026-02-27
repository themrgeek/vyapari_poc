from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.email_draft import EmailDraftCreate, EmailDraftUpdate, EmailDraftResponse
from app.services import email_draft_service, match_service

router = APIRouter(prefix="/email-drafts", tags=["email-drafts"])


@router.post("/", response_model=EmailDraftResponse, status_code=201)
async def create_email_draft(
    payload: EmailDraftCreate, db: AsyncSession = Depends(get_db)
):
    match = await match_service.get_match(db, payload.match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return await email_draft_service.create_email_draft(db, payload)


@router.get("/", response_model=list[EmailDraftResponse])
async def list_email_drafts(
    match_id: str | None = None,
    approved: bool | None = None,
    sent: bool | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await email_draft_service.list_email_drafts(
        db, match_id=match_id, approved=approved, sent=sent,
        skip=skip, limit=limit,
    )


@router.get("/{draft_id}", response_model=EmailDraftResponse)
async def get_email_draft(draft_id: str, db: AsyncSession = Depends(get_db)):
    draft = await email_draft_service.get_email_draft(db, draft_id)
    if not draft:
        raise HTTPException(status_code=404, detail="Email draft not found")
    return draft


@router.patch("/{draft_id}", response_model=EmailDraftResponse)
async def update_email_draft(
    draft_id: str, payload: EmailDraftUpdate, db: AsyncSession = Depends(get_db)
):
    draft = await email_draft_service.update_email_draft(db, draft_id, payload)
    if not draft:
        raise HTTPException(status_code=404, detail="Email draft not found")
    return draft


@router.delete("/{draft_id}", status_code=204)
async def delete_email_draft(draft_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await email_draft_service.delete_email_draft(db, draft_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Email draft not found")
