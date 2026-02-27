import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.email_draft import EmailDraft
from app.models.match import Match
from app.models.negotiation import Negotiation, NegotiationMessage
from app.models.user import User
from sqlalchemy import func, select

from app.schemas.api import (
    AcceptDealRequest,
    AcceptDealResponse,
    EmailResponse,
    FindMatchesRequest,
    FindMatchesResponse,
    GenerateEmailRequest,
    GenerateEmailResponse,
    MatchResult,
    NegotiateRespondRequest,
    NegotiateResponse,
    NegotiationHistoryResponse,
    NegotiationMessageOut,
    RegisterRequest,
    RegisterResponse,
    SaveEmailRequest,
    StartNegotiationRequest,
    StatsResponse,
)
from app.schemas.email_draft import EmailDraftCreate, EmailDraftUpdate
from app.schemas.user import UserCreate
from app.services import email_draft_service, match_service, user_service
from app.services.email_agent import CompanyInfo, generate_outreach_email
from app.services.negotiation_engine import generate_response
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/users/register", response_model=RegisterResponse, status_code=201)
async def register_user(
    payload: RegisterRequest, db: AsyncSession = Depends(get_db)
):
    existing = await user_service.get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = await user_service.create_user(
        db, UserCreate(**payload.model_dump())
    )
    get_vector_store().add_user(
        user_id=user.id,
        user_type=user.user_type,
        company_name=user.company_name,
        description=user.description,
    )
    return RegisterResponse(user_id=user.id)


@router.post("/matches/find", response_model=FindMatchesResponse)
async def find_matches(
    payload: FindMatchesRequest, db: AsyncSession = Depends(get_db)
):
    user = await user_service.get_user(db, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    raw_matches = get_vector_store().find_matches(
        user_id=user.id,
        user_type=user.user_type,
        company_name=user.company_name,
        description=user.description,
        limit=5,
    )

    results: list[MatchResult] = []
    for m in raw_matches:
        matched_user = await user_service.get_user(db, m["user_id"])
        results.append(
            MatchResult(
                user_id=m["user_id"],
                company_name=matched_user.company_name if matched_user else "Unknown",
                match_score=m["score"],
            )
        )

    return FindMatchesResponse(
        user_id=user.id,
        user_type=user.user_type,
        matches=results,
    )


# ── Email generation (LLM agent) ────────────────────────────────────


@router.post("/emails/generate", response_model=GenerateEmailResponse)
async def generate_email(
    payload: GenerateEmailRequest, db: AsyncSession = Depends(get_db)
):
    match = await match_service.get_match(db, payload.match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    buyer = await user_service.get_user(db, match.buyer_id)
    supplier = await user_service.get_user(db, match.supplier_id)
    if not buyer or not supplier:
        raise HTTPException(status_code=404, detail="Buyer or supplier not found")

    result = await generate_outreach_email(
        buyer=CompanyInfo(company_name=buyer.company_name, description=buyer.description),
        supplier=CompanyInfo(company_name=supplier.company_name, description=supplier.description),
    )

    return GenerateEmailResponse(
        match_id=match.id,
        buyer_company=buyer.company_name,
        supplier_company=supplier.company_name,
        content=result["content"],
        source=result["source"],
    )


# ── Email management (POC) ──────────────────────────────────────────


def _draft_to_response(draft, message: str) -> EmailResponse:
    return EmailResponse(
        draft_id=draft.id,
        match_id=draft.match_id,
        content=draft.content,
        approved=draft.approved,
        sent=draft.sent,
        message=message,
    )


@router.post("/emails/save", response_model=EmailResponse, status_code=201)
async def save_email(
    payload: SaveEmailRequest, db: AsyncSession = Depends(get_db)
):
    match = await match_service.get_match(db, payload.match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    draft = await email_draft_service.create_email_draft(
        db, EmailDraftCreate(match_id=payload.match_id, content=payload.content)
    )
    return _draft_to_response(draft, "Draft saved")


@router.post("/emails/approve/{draft_id}", response_model=EmailResponse)
async def approve_email(draft_id: str, db: AsyncSession = Depends(get_db)):
    draft = await email_draft_service.update_email_draft(
        db, draft_id, EmailDraftUpdate(approved=True)
    )
    if not draft:
        raise HTTPException(status_code=404, detail="Email draft not found")
    return _draft_to_response(draft, "Email approved")


@router.post("/emails/send/{draft_id}", response_model=EmailResponse)
async def send_email(draft_id: str, db: AsyncSession = Depends(get_db)):
    draft = await email_draft_service.get_email_draft(db, draft_id)
    if not draft:
        raise HTTPException(status_code=404, detail="Email draft not found")
    if not draft.approved:
        raise HTTPException(status_code=400, detail="Email must be approved before sending")

    logger.info("=" * 60)
    logger.info("SENDING EMAIL (simulated)")
    logger.info("  Draft ID : %s", draft.id)
    logger.info("  Match ID : %s", draft.match_id)
    logger.info("  Content  : %s", draft.content[:200])
    logger.info("=" * 60)

    draft = await email_draft_service.update_email_draft(
        db, draft_id, EmailDraftUpdate(sent=True)
    )
    return _draft_to_response(draft, "Email sent (simulated)")


# ── Negotiation ──────────────────────────────────────────────────────


def _msg_to_out(msg: NegotiationMessage) -> NegotiationMessageOut:
    return NegotiationMessageOut(
        id=msg.id,
        role=msg.role,
        content=msg.content,
        created_at=msg.created_at.isoformat(),
    )


@router.post("/negotiate/start", response_model=NegotiationHistoryResponse, status_code=201)
async def start_negotiation(
    payload: StartNegotiationRequest, db: AsyncSession = Depends(get_db)
):
    match = await match_service.get_match(db, payload.match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    negotiation = Negotiation(match_id=payload.match_id)
    db.add(negotiation)
    await db.flush()

    opener = NegotiationMessage(
        negotiation_id=negotiation.id,
        role="ai",
        content=(
            "Welcome to the negotiation table! I'm here to help facilitate this deal. "
            "Feel free to discuss pricing, delivery timelines, quantities, quality requirements, "
            "or payment terms. What would you like to start with?"
        ),
    )
    db.add(opener)
    await db.commit()
    await db.refresh(negotiation)
    await db.refresh(opener)

    return NegotiationHistoryResponse(
        deal_id=negotiation.id,
        match_id=negotiation.match_id,
        status=negotiation.status,
        messages=[_msg_to_out(opener)],
    )


@router.post("/negotiate/respond", response_model=NegotiateResponse)
async def negotiate_respond(
    payload: NegotiateRespondRequest, db: AsyncSession = Depends(get_db)
):
    negotiation = await db.get(Negotiation, payload.deal_id)
    if not negotiation:
        raise HTTPException(status_code=404, detail="Negotiation not found")
    if negotiation.status != "negotiating":
        raise HTTPException(status_code=400, detail=f"Negotiation already {negotiation.status}")

    user_msg = NegotiationMessage(
        negotiation_id=negotiation.id,
        role="user",
        content=payload.message,
    )
    db.add(user_msg)

    result = generate_response(payload.message, negotiation.status)

    ai_msg = NegotiationMessage(
        negotiation_id=negotiation.id,
        role="ai",
        content=result["content"],
    )
    db.add(ai_msg)

    if result["suggested_status"] != negotiation.status:
        negotiation.status = result["suggested_status"]

    await db.commit()
    await db.refresh(ai_msg)
    await db.refresh(negotiation)

    return NegotiateResponse(
        deal_id=negotiation.id,
        ai_message=_msg_to_out(ai_msg),
        status=negotiation.status,
    )


@router.get("/negotiate/{deal_id}/history", response_model=NegotiationHistoryResponse)
async def negotiation_history(deal_id: str, db: AsyncSession = Depends(get_db)):
    negotiation = await db.get(Negotiation, deal_id)
    if not negotiation:
        raise HTTPException(status_code=404, detail="Negotiation not found")

    from sqlalchemy import select
    stmt = select(NegotiationMessage).where(
        NegotiationMessage.negotiation_id == deal_id
    ).order_by(NegotiationMessage.created_at)
    result = await db.execute(stmt)
    messages = list(result.scalars().all())

    return NegotiationHistoryResponse(
        deal_id=negotiation.id,
        match_id=negotiation.match_id,
        status=negotiation.status,
        messages=[_msg_to_out(m) for m in messages],
    )


@router.post("/negotiate/accept", response_model=AcceptDealResponse)
async def accept_deal(
    payload: AcceptDealRequest, db: AsyncSession = Depends(get_db)
):
    negotiation = await db.get(Negotiation, payload.deal_id)
    if not negotiation:
        raise HTTPException(status_code=404, detail="Negotiation not found")
    if negotiation.status != "negotiating":
        raise HTTPException(status_code=400, detail=f"Negotiation already {negotiation.status}")

    negotiation.status = "accepted"

    closing = NegotiationMessage(
        negotiation_id=negotiation.id,
        role="ai",
        content=(
            "Deal accepted! Congratulations on reaching an agreement. "
            "We'll prepare the formal documentation and next steps. "
            "Thank you for a productive negotiation!"
        ),
    )
    db.add(closing)
    await db.commit()

    return AcceptDealResponse(
        deal_id=negotiation.id,
        status="accepted",
        message="Deal accepted successfully",
    )


# ── Analytics ────────────────────────────────────────────────────────


@router.get("/analytics/stats", response_model=StatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    total_users = (await db.execute(select(func.count(User.id)))).scalar() or 0
    total_matches = (await db.execute(select(func.count(Match.id)))).scalar() or 0

    avg_score = (await db.execute(select(func.avg(Match.match_score)))).scalar()
    avg_match_score = round(float(avg_score), 4) if avg_score is not None else 0.0

    matches_with_approval = (
        await db.execute(
            select(func.count(func.distinct(EmailDraft.match_id))).where(
                EmailDraft.approved.is_(True)
            )
        )
    ).scalar() or 0

    success_rate = (
        round(matches_with_approval / total_matches, 4) if total_matches > 0 else 0.0
    )

    return StatsResponse(
        total_users=total_users,
        total_matches=total_matches,
        avg_match_score=avg_match_score,
        success_rate=success_rate,
    )
