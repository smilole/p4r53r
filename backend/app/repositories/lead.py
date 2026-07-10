from sqlalchemy import select

from app.models.enums import LeadStatus
from app.models.lead import Lead
from app.repositories.base import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    model = Lead

    async def get_by_telegram_message_id(
        self,
        telegram_message_id: int,
    ) -> Lead | None:
        result = await self.session.scalars(
            select(Lead).where(Lead.telegram_message_id == telegram_message_id)
        )
        return result.one_or_none()

    async def list_by_status(
        self,
        status: LeadStatus | None,
        *,
        offset: int,
        limit: int,
    ) -> list[Lead]:
        statement = select(Lead)
        if status is not None:
            statement = statement.where(Lead.status == status)

        result = await self.session.scalars(statement.offset(offset).limit(limit))
        return list(result)
