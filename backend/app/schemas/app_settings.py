from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class AppSettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    auto_reply_enabled: bool


class AppSettingsUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    auto_reply_enabled: bool
