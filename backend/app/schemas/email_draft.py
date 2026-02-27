from datetime import datetime

from pydantic import BaseModel


class EmailDraftCreate(BaseModel):
    match_id: str
    content: str


class EmailDraftUpdate(BaseModel):
    content: str | None = None
    approved: bool | None = None
    sent: bool | None = None


class EmailDraftResponse(BaseModel):
    id: str
    match_id: str
    content: str
    approved: bool
    sent: bool
    created_at: datetime

    model_config = {"from_attributes": True}
