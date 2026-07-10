from __future__ import annotations

from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy import Enum, ForeignKey, Integer, JSON, String, text
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import LeadStatus
from app.models.mixins import IdMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.reply import Reply
    from app.models.telegram_message import TelegramMessage


class Lead(IdMixin, TimestampMixin, Base):
    __tablename__ = "leads"

    telegram_message_id: Mapped[int] = mapped_column(
        ForeignKey("telegram_messages.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    status: Mapped[LeadStatus] = mapped_column(
        Enum(LeadStatus, name="lead_status"),
        default=LeadStatus.NEW,
        server_default=text("'NEW'"),
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"), nullable=False)
    category: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    matched_keywords: Mapped[list[str]] = mapped_column(
        MutableList.as_mutable(JSON),
        default=list,
        server_default=sa.text("'[]'"),
        nullable=False,
    )

    telegram_message: Mapped[TelegramMessage] = relationship(
        back_populates="lead",
        lazy="selectin",
    )
    replies: Mapped[list[Reply]] = relationship(
        back_populates="lead",
        lazy="selectin",
        cascade="all, delete-orphan",
    )