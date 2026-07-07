from sqlalchemy import select

from app.models.telegram_message import TelegramMessage
from app.repositories.base import BaseRepository


class TelegramMessageRepository(BaseRepository[TelegramMessage]):
    model = TelegramMessage

    async def get_by_chat_message_id(
        self,
        *,
        telegram_chat_id: int,
        telegram_message_id: int,
    ) -> TelegramMessage | None:
        result = await self.session.scalars(
            select(TelegramMessage).where(
                TelegramMessage.telegram_chat_id == telegram_chat_id,
                TelegramMessage.telegram_message_id == telegram_message_id,
            )
        )
        return result.one_or_none()
