from __future__ import annotations

from datetime import datetime, timezone

from app.models.reply import Reply
from app.repositories.lead import LeadRepository
from app.repositories.reply import ReplyRepository
from app.services.lead import LeadNotFoundError
from app.services.telegram_sender import TelegramMessageSender


class ReplySendingService:
    def __init__(self, lead_repository: LeadRepository, sender: TelegramMessageSender) -> None:
        self.lead_repository = lead_repository
        self.reply_repository = ReplyRepository(lead_repository.session)
        self.sender = sender

    async def send_reply(self, lead_id: int, text: str) -> Reply:
        lead = await self.lead_repository.get(lead_id)
        if lead is None:
            raise LeadNotFoundError(lead_id)

        message = lead.telegram_message
        telegram_message_id = await self.sender.send_reply(
            account_id=message.telegram_account_id,
            chat_telegram_id=message.chat.telegram_id,
            reply_to_message_id=message.telegram_message_id,
            text=text,
        )

        return await self.reply_repository.create(
            lead_id=lead_id,
            text=text,
            telegram_reply_message_id=None,
            sent_at=datetime.now(timezone.utc),
        )
