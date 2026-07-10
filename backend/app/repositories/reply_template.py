from sqlalchemy import select

from app.models.reply_template import ReplyTemplate
from app.repositories.base import BaseRepository


class ReplyTemplateRepository(BaseRepository[ReplyTemplate]):
    model = ReplyTemplate

    async def list_active(self) -> list[ReplyTemplate]:
        result = await self.session.scalars(
            select(ReplyTemplate).where(ReplyTemplate.is_active.is_(True))
        )
        return list(result)

    async def list_all(self) -> list[ReplyTemplate]:
        return await self.list()
