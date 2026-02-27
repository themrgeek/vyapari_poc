import uuid
from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    company_name: Mapped[str] = mapped_column(String(255))
    user_type: Mapped[str] = mapped_column(String(20))  # 'buyer' | 'supplier'
    description: Mapped[str | None] = mapped_column(Text, default=None)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    buyer_matches: Mapped[list["Match"]] = relationship(
        "Match", foreign_keys="Match.buyer_id", back_populates="buyer"
    )
    supplier_matches: Mapped[list["Match"]] = relationship(
        "Match", foreign_keys="Match.supplier_id", back_populates="supplier"
    )
