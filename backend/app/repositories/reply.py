from sqlalchemy import select

from app.models.reply import Reply
from app.repositories.base import BaseRepository


class ReplyRepository(BaseRepository[Reply]):
    model = Reply

    async def list_by_lead_id(self, lead_id: int) -> list[Reply]:
        result = await self.session.scalars(
            select(Reply)
            .where(Reply.lead_id == lead_id)
            .order_by(Reply.sent_at.asc())
        )
        return list(result)
