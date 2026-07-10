from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import IdMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.telegram_message import TelegramMessage


class TelegramChat(IdMixin, TimestampMixin, Base):
    __tablename__ = "telegram_chats"
    __table_args__ = (
        UniqueConstraint("telegram_id", name="uq_telegram_chats_telegram_id"),
    )

    telegram_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    username: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    chat_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    messages: Mapped[list[TelegramMessage]] = relationship(
        back_populates="chat",
        lazy="selectin",
    )
