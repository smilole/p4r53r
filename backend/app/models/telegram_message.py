from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    false,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import IdMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.lead import Lead
    from app.models.reply import Reply
    from app.models.telegram_account import TelegramAccount
    from app.models.telegram_chat import TelegramChat


class TelegramMessage(IdMixin, TimestampMixin, Base):
    __tablename__ = "telegram_messages"
    __table_args__ = (
        UniqueConstraint(
            "telegram_chat_id",
            "telegram_message_id",
            name="uq_telegram_messages_chat_id_message_id",
        ),
    )

    telegram_chat_id: Mapped[int] = mapped_column(
        ForeignKey("telegram_chats.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    telegram_account_id: Mapped[int] = mapped_column(
        ForeignKey("telegram_accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    telegram_message_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    sender_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    sender_username: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    sender_first_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sender_last_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    message_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_comment: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
        index=True,
    )
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
        index=True,
    )

    chat: Mapped[TelegramChat] = relationship(
        back_populates="messages",
        lazy="selectin",
    )
    account: Mapped[TelegramAccount] = relationship(
        back_populates="messages",
        lazy="selectin",
    )
    lead: Mapped[Lead | None] = relationship(
        back_populates="telegram_message",
        uselist=False,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    reply_messages: Mapped[list[Reply]] = relationship(
        back_populates="telegram_reply_message",
        lazy="selectin",
        foreign_keys="Reply.telegram_reply_message_id",
    )
