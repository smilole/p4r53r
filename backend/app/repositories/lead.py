from sqlalchemy import select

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
