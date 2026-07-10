from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from telethon import TelegramClient, errors, events

if TYPE_CHECKING:
    from app.services.message_ingestion import MessageIngestionService
    from app.telegram.manager import TelegramClientManager

logger = logging.getLogger(__name__)


async def handle_incoming_message(
    event: events.NewMessage.Event,
    *,
    account_id: int,
    ingestion_service: MessageIngestionService,
) -> None:
    await ingestion_service.process_event(event, account_id)


def register_message_handler(
    client: TelegramClient,
    *,
    account_id: int,
    manager: TelegramClientManager,
    ingestion_service: MessageIngestionService,
) -> None:
    """Attach a ``NewMessage`` listener for groups, channels and comments."""

    async def _on_new_message(event: events.NewMessage.Event) -> None:
        # Only group chats, broadcast channels and their linked discussion
        # (comment) threads are relevant; private conversations are ignored.
        if event.is_private:
            return

        try:
            await handle_incoming_message(
                event,
                account_id=account_id,
                ingestion_service=ingestion_service,
            )
        except errors.RPCError as error:
            await manager.handle_account_error(account_id, error)
        except Exception:  # noqa: BLE001 - never let a bad message kill the loop
            logger.exception(
                "failed to handle telegram message",
                extra={"account_id": account_id, "chat_id": event.chat_id},
            )

    client.add_event_handler(_on_new_message, events.NewMessage())
