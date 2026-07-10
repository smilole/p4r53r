from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.telegram_chat import TelegramChat
from app.repositories.base import BaseRepository


class TelegramChatRepository(BaseRepository[TelegramChat]):
    model = TelegramChat

    async def get_by_telegram_id(self, telegram_id: int) -> TelegramChat | None:
        result = await self.session.scalars(
            select(TelegramChat).where(TelegramChat.telegram_id == telegram_id)
        )
        return result.one_or_none()

    async def get_or_create(
            self,
            *,
            telegram_id: int,
            title: str,
            username: str | None,
            chat_type: str,
    ) -> TelegramChat:
        chat = await self.get_by_telegram_id(telegram_id)
        if chat is not None:
            if chat.title != title or chat.username != username:
                return await self.update(chat, title=title, username=username)
            return chat

        try:
            return await self.create(
                telegram_id=telegram_id,
                title=title,
                username=username,
                chat_type=chat_type,
            )
        except IntegrityError:
            await self.session.rollback()
            chat = await self.get_by_telegram_id(telegram_id)
            if chat is not None:
                return chat
            raise