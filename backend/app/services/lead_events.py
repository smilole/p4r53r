from __future__ import annotations

from typing import Protocol

from app.models.lead import Lead


class LeadEventPublisher(Protocol):
    async def lead_created(self, lead: Lead) -> None:
        ...
