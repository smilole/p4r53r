from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import TelegramAccountStatus
from app.models.mixins import IdMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.telegram_message import TelegramMessage


class TelegramAccount(IdMixin, TimestampMixin, Base):
    __tablename__ = "telegram_accounts"

    phone: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    session_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        nullable=False,
    )
    status: Mapped[TelegramAccountStatus] = mapped_column(
        Enum(TelegramAccountStatus, name="telegram_account_status"),
        default=TelegramAccountStatus.INACTIVE,
        server_default=TelegramAccountStatus.INACTIVE.value,
        nullable=False,
        index=True,
    )

    messages: Mapped[list[TelegramMessage]] = relationship(
        back_populates="account",
        lazy="selectin",
    )
