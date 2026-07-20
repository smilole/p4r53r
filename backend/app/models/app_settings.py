from __future__ import annotations

from sqlalchemy import Boolean, false
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.mixins import IdMixin, TimestampMixin


class AppSettings(IdMixin, TimestampMixin, Base):
    __tablename__ = "app_settings"

    auto_reply_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
    )
