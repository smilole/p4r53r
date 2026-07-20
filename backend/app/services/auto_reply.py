from __future__ import annotations

import asyncio
import logging
import random
from datetime import datetime, timezone
from typing import Protocol

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from telethon import errors

from app.repositories.app_settings import AppSettingsRepository
from app.repositories.lead import LeadRepository
from app.repositories.reply import ReplyRepository
from app.repositories.reply_template import ReplyTemplateRepository
from app.services.reply_generation import SafeFormatDict
from app.services.telegram_sender import TelegramMessageSender

logger = logging.getLogger(__name__)

MIN_DELAY_SECONDS = 60
MAX_DELAY_SECONDS = 300


class AutoReplyScheduler(Protocol):
    def schedule(self, lead_id: int) -> None:
        ...


class AutoReplyService(AutoReplyScheduler):
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        sender: TelegramMessageSender | None = None,
    ) -> None:
        self._session_factory = session_factory
        self.sender = sender
        self._pending_tasks: set[asyncio.Task[None]] = set()

    def schedule(self, lead_id: int) -> None:
        task = asyncio.create_task(self._send_after_delay(lead_id))
        self._pending_tasks.add(task)
        task.add_done_callback(self._pending_tasks.discard)

    async def _send_after_delay(self, lead_id: int) -> None:
        delay = random.uniform(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
        await asyncio.sleep(delay)

        async with self._session_factory() as session:
            settings_repository = AppSettingsRepository(session)
            settings = await settings_repository.get_settings()
            if not settings.auto_reply_enabled:
                logger.debug(
                    "auto reply skipped because it is disabled",
                    extra={"lead_id": lead_id},
                )
                return

            reply_repository = ReplyRepository(session)
            existing_replies = await reply_repository.list_by_lead_id(lead_id)
            if existing_replies:
                logger.debug(
                    "auto reply skipped because lead already has a reply",
                    extra={"lead_id": lead_id},
                )
                return

            lead_repository = LeadRepository(session)
            lead = await lead_repository.get(lead_id)
            if lead is None:
                logger.debug(
                    "auto reply skipped because lead no longer exists",
                    extra={"lead_id": lead_id},
                )
                return

            template_repository = ReplyTemplateRepository(session)
            templates = await template_repository.list_active()
            if not templates:
                logger.warning(
                    "auto reply skipped because there are no active reply templates",
                    extra={"lead_id": lead_id},
                )
                return

            template = random.choice(templates)
            context = SafeFormatDict(
                sender_name=(
                    lead.telegram_message.sender_first_name
                    or lead.telegram_message.sender_username
                    or "коллега"
                ),
                chat_title=lead.telegram_message.chat.title,
                category=lead.category or "",
            )
            text = template.body.format_map(context)

            if self.sender is None:
                logger.error(
                    "auto reply skipped because no telegram sender is configured",
                    extra={"lead_id": lead_id},
                )
                return

            message = lead.telegram_message
            try:
                await self.sender.send_reply(
                    account_id=message.telegram_account_id,
                    chat_telegram_id=message.chat.telegram_id,
                    reply_to_message_id=message.telegram_message_id,
                    text=text,
                )
            except (RuntimeError, errors.RPCError):
                logger.exception(
                    "failed to send automatic reply",
                    extra={"lead_id": lead_id},
                )
                return

            await reply_repository.create(
                lead_id=lead_id,
                text=text,
                telegram_reply_message_id=None,
                sent_at=datetime.now(timezone.utc),
                is_automatic=True,
            )
            await session.commit()
            logger.info(
                "automatic reply sent",
                extra={"lead_id": lead_id, "template_id": template.id},
            )
