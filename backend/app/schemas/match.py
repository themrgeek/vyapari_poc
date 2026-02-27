from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class MatchStatus(str, Enum):
    pending = "pending"
    contacted = "contacted"
    accepted = "accepted"


class MatchCreate(BaseModel):
    buyer_id: str
    supplier_id: str
    match_score: float = Field(..., ge=0.0, le=1.0)


class MatchUpdate(BaseModel):
    status: MatchStatus | None = None
    match_score: float | None = Field(None, ge=0.0, le=1.0)


class MatchResponse(BaseModel):
    id: str
    buyer_id: str
    supplier_id: str
    match_score: float
    status: MatchStatus
    created_at: datetime

    model_config = {"from_attributes": True}
