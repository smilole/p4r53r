from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Text, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import IdMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.lead import Lead
    from app.models.telegram_message import TelegramMessage


class Reply(IdMixin, TimestampMixin, Base):
    __tablename__ = "replies"

    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    telegram_reply_message_id: Mapped[int | None] = mapped_column(
        ForeignKey("telegram_messages.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_automatic: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
    )

    lead: Mapped[Lead] = relationship(
        back_populates="replies",
        lazy="selectin",
    )
    telegram_reply_message: Mapped[TelegramMessage | None] = relationship(
        back_populates="reply_messages",
        lazy="selectin",
        foreign_keys=[telegram_reply_message_id],
    )
