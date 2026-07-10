from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReplyTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    body: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ReplyTemplateCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    body: str


class ReplyTemplateUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    body: str
    is_active: bool
