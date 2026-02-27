import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    buyer_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    supplier_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    match_score: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )  # 'pending' | 'contacted' | 'accepted'
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    buyer: Mapped["User"] = relationship(
        "User", foreign_keys=[buyer_id], back_populates="buyer_matches"
    )
    supplier: Mapped["User"] = relationship(
        "User", foreign_keys=[supplier_id], back_populates="supplier_matches"
    )
    email_drafts: Mapped[list["EmailDraft"]] = relationship(
        "EmailDraft", back_populates="match"
    )
