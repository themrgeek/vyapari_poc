from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.email_draft import EmailDraft
from app.schemas.email_draft import EmailDraftCreate, EmailDraftUpdate


async def create_email_draft(
    db: AsyncSession, payload: EmailDraftCreate
) -> EmailDraft:
    draft = EmailDraft(**payload.model_dump())
    db.add(draft)
    await db.commit()
    await db.refresh(draft)
    return draft


async def get_email_draft(db: AsyncSession, draft_id: str) -> EmailDraft | None:
    return await db.get(EmailDraft, draft_id)


async def list_email_drafts(
    db: AsyncSession,
    match_id: str | None = None,
    approved: bool | None = None,
    sent: bool | None = None,
    skip: int = 0,
    limit: int = 50,
) -> list[EmailDraft]:
    stmt = select(EmailDraft)
    if match_id:
        stmt = stmt.where(EmailDraft.match_id == match_id)
    if approved is not None:
        stmt = stmt.where(EmailDraft.approved == approved)
    if sent is not None:
        stmt = stmt.where(EmailDraft.sent == sent)
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def update_email_draft(
    db: AsyncSession, draft_id: str, payload: EmailDraftUpdate
) -> EmailDraft | None:
    draft = await db.get(EmailDraft, draft_id)
    if not draft:
        return None
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(draft, field, value)
    await db.commit()
    await db.refresh(draft)
    return draft


async def delete_email_draft(db: AsyncSession, draft_id: str) -> bool:
    draft = await db.get(EmailDraft, draft_id)
    if not draft:
        return False
    await db.delete(draft)
    await db.commit()
    return True
