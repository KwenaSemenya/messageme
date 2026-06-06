import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = (UniqueConstraint("participant1_id", "participant2_id", name="uq_conversation_participants"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    participant1_id: Mapped[str] = mapped_column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    participant2_id: Mapped[str] = mapped_column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    participant1 = relationship("User", foreign_keys=[participant1_id], back_populates="conversations_as_p1")
    participant2 = relationship("User", foreign_keys=[participant2_id], back_populates="conversations_as_p2")
    messages = relationship("Message", back_populates="conversation", lazy="select", cascade="all, delete-orphan")
