from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.match import Match
from app.schemas.match import MatchCreate, MatchUpdate


async def create_match(db: AsyncSession, payload: MatchCreate) -> Match:
    match = Match(**payload.model_dump())
    db.add(match)
    await db.commit()
    await db.refresh(match)
    return match


async def get_match(db: AsyncSession, match_id: str) -> Match | None:
    return await db.get(Match, match_id)


async def list_matches(
    db: AsyncSession,
    buyer_id: str | None = None,
    supplier_id: str | None = None,
    status: str | None = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Match]:
    stmt = select(Match)
    if buyer_id:
        stmt = stmt.where(Match.buyer_id == buyer_id)
    if supplier_id:
        stmt = stmt.where(Match.supplier_id == supplier_id)
    if status:
        stmt = stmt.where(Match.status == status)
    stmt = stmt.order_by(Match.match_score.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def update_match(
    db: AsyncSession, match_id: str, payload: MatchUpdate
) -> Match | None:
    match = await db.get(Match, match_id)
    if not match:
        return None
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(match, field, value)
    await db.commit()
    await db.refresh(match)
    return match


async def delete_match(db: AsyncSession, match_id: str) -> bool:
    match = await db.get(Match, match_id)
    if not match:
        return False
    await db.delete(match)
    await db.commit()
    return True
