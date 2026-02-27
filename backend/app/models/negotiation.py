import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Negotiation(Base):
    __tablename__ = "negotiations"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    match_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("matches.id"), index=True
    )
    status: Mapped[str] = mapped_column(
        String(20), default="negotiating"
    )  # 'negotiating' | 'accepted' | 'rejected'
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    match: Mapped["Match"] = relationship("Match")
    messages: Mapped[list["NegotiationMessage"]] = relationship(
        "NegotiationMessage", back_populates="negotiation", order_by="NegotiationMessage.created_at"
    )


class NegotiationMessage(Base):
    __tablename__ = "negotiation_messages"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    negotiation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("negotiations.id"), index=True
    )
    role: Mapped[str] = mapped_column(String(10))  # 'user' | 'ai'
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    negotiation: Mapped["Negotiation"] = relationship(
        "Negotiation", back_populates="messages"
    )
