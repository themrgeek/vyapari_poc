from pydantic import BaseModel, Field


class MatchmakingResult(BaseModel):
    user_id: str
    score: float = Field(..., ge=0.0, le=1.0)
    document: str


class MatchmakingResponse(BaseModel):
    query_user_id: str
    results: list[MatchmakingResult]
