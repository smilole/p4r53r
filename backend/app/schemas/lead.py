from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import LeadStatus


class TelegramChatRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    username: str | None
    chat_type: str


class TelegramMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    sender_username: str | None
    sender_first_name: str | None
    sender_last_name: str | None
    message_date: datetime
    is_comment: bool
    chat: TelegramChatRead


class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: LeadStatus
    score: int
    category: str | None
    matched_keywords: list[str]
    created_at: datetime
    updated_at: datetime
    telegram_message: TelegramMessageRead


class LeadStatusUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: LeadStatus
