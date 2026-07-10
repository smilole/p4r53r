from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReplyCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    text: str


class ReplyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lead_id: int
    text: str
    sent_at: datetime
    created_at: datetime
