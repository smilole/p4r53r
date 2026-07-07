from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String, false, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import LeadPriority, LeadStatus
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
    priority: Mapped[LeadPriority] = mapped_column(
        Enum(LeadPriority, name="lead_priority"),
        default=LeadPriority.MEDIUM,
        server_default=text("'MEDIUM'"),
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"), nullable=False)
    manager_note: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
        index=True,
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
