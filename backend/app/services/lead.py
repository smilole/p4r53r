from __future__ import annotations

from app.models.lead import Lead
from app.models.enums import LeadStatus
from app.models.reply import Reply
from app.repositories.lead import LeadRepository
from app.repositories.reply import ReplyRepository


class LeadNotFoundError(Exception):
    def __init__(self, lead_id: int) -> None:
        self.lead_id = lead_id
        super().__init__(f"Lead with id={lead_id} not found")


class LeadService:
    def __init__(
        self,
        repository: LeadRepository,
        reply_repository: ReplyRepository,
    ) -> None:
        self.repository = repository
        self.reply_repository = reply_repository

    async def list_leads(
        self,
        status: LeadStatus | None,
        offset: int,
        limit: int,
    ) -> list[Lead]:
        return await self.repository.list_by_status(status, offset=offset, limit=limit)

    async def get_lead(self, lead_id: int) -> Lead:
        lead = await self.repository.get(lead_id)
        if lead is None:
            raise LeadNotFoundError(lead_id)
        return lead

    async def get_replies(self, lead_id: int) -> list[Reply]:
        await self.get_lead(lead_id)
        return await self.reply_repository.list_by_lead_id(lead_id)

    async def delete_lead(self, lead_id: int) -> None:
        lead = await self.get_lead(lead_id)
        await self.repository.delete(lead)

    async def update_status(self, lead_id: int, status: LeadStatus) -> Lead:
        lead = await self.get_lead(lead_id)
        return await self.repository.update(lead, status=status)
