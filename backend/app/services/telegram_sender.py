from __future__ import annotations

from typing import Protocol


class TelegramMessageSender(Protocol):
    async def send_reply(
        self,
        *,
        account_id: int,
        chat_telegram_id: int,
        reply_to_message_id: int,
        text: str,
    ) -> int:
        ...
