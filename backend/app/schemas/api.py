from pydantic import BaseModel, Field

from app.schemas.user import UserType


class RegisterRequest(BaseModel):
    email: str = Field(..., max_length=255)
    company_name: str = Field(..., max_length=255)
    user_type: UserType
    description: str | None = None


class RegisterResponse(BaseModel):
    user_id: str
    message: str = "User registered successfully"


class FindMatchesRequest(BaseModel):
    user_id: str


class MatchResult(BaseModel):
    user_id: str
    company_name: str
    match_score: float = Field(..., ge=0.0, le=1.0)


class FindMatchesResponse(BaseModel):
    user_id: str
    user_type: str
    matches: list[MatchResult]


class SaveEmailRequest(BaseModel):
    match_id: str
    content: str


class GenerateEmailRequest(BaseModel):
    match_id: str


class GenerateEmailResponse(BaseModel):
    match_id: str
    buyer_company: str
    supplier_company: str
    content: str
    source: str = Field(..., description="'openai', 'ollama', or 'mock'")


class EmailResponse(BaseModel):
    draft_id: str
    match_id: str
    content: str
    approved: bool
    sent: bool
    message: str


# ── Negotiation ──────────────────────────────────────────────────────


class StartNegotiationRequest(BaseModel):
    match_id: str


class NegotiateRespondRequest(BaseModel):
    deal_id: str
    message: str


class NegotiationMessageOut(BaseModel):
    id: str
    role: str
    content: str
    created_at: str

    model_config = {"from_attributes": True}


class NegotiateResponse(BaseModel):
    deal_id: str
    ai_message: NegotiationMessageOut
    status: str


class NegotiationHistoryResponse(BaseModel):
    deal_id: str
    match_id: str
    status: str
    messages: list[NegotiationMessageOut]


class AcceptDealRequest(BaseModel):
    deal_id: str


class AcceptDealResponse(BaseModel):
    deal_id: str
    status: str
    message: str


# ── Analytics ────────────────────────────────────────────────────────


class StatsResponse(BaseModel):
    total_users: int
    total_matches: int
    avg_match_score: float
    success_rate: float = Field(
        ..., ge=0.0, le=1.0,
        description="Fraction of matches that led to at least one approved email",
    )
