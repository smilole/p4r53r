from __future__ import annotations

import logging
from datetime import timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from telethon import events

from app.repositories.lead import LeadRepository
from app.repositories.telegram_chat import TelegramChatRepository
from app.repositories.telegram_message import TelegramMessageRepository
from app.services.auto_reply import AutoReplyScheduler
from app.services.lead_classifier import LeadClassifier
from app.services.lead_events import LeadEventPublisher

logger = logging.getLogger(__name__)


class MessageIngestionService:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        event_publisher: LeadEventPublisher | None = None,
        auto_reply_scheduler: AutoReplyScheduler | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._event_publisher = event_publisher
        self._auto_reply_scheduler = auto_reply_scheduler

    async def process_event(
        self,
        event: events.NewMessage.Event,
        account_id: int,
    ) -> None:
        text = self._extract_text(event)
        if text is None:
            logger.debug(
                "telegram message skipped because it has no text",
                extra={
                    "account_id": account_id,
                    "chat_id": event.chat_id,
                    "message_id": event.id,
                },
            )
            return

        async with self._session_factory() as session:
            chat_repository = TelegramChatRepository(session)
            message_repository = TelegramMessageRepository(session)
            lead_repository = LeadRepository(session)

            telegram_chat = await self._get_or_create_chat(event, chat_repository)
            existing_message = await message_repository.get_by_chat_message_id(
                telegram_chat_id=telegram_chat.id,
                telegram_message_id=event.id,
            )
            if existing_message is not None:
                logger.debug(
                    "telegram message already ingested",
                    extra={
                        "account_id": account_id,
                        "chat_id": telegram_chat.telegram_id,
                        "message_id": event.id,
                    },
                )
                await session.rollback()
                return

            sender = await event.get_sender()
            message = await message_repository.create(
                telegram_chat_id=telegram_chat.id,
                telegram_account_id=account_id,
                telegram_message_id=event.id,
                sender_id=event.sender_id or 0,
                sender_username=getattr(sender, "username", None),
                sender_first_name=getattr(sender, "first_name", None),
                sender_last_name=getattr(sender, "last_name", None),
                text=text,
                message_date=self._normalize_message_date(event),
                is_comment=self._is_comment(event),
            )

            classification = LeadClassifier.classify(text)
            if not classification["is_lead"]:
                await session.commit()
                logger.debug(
                    "telegram message stored and classified as non-lead",
                    extra={
                        "account_id": account_id,
                        "chat_id": telegram_chat.telegram_id,
                        "message_id": event.id,
                        "score": classification["score"],
                    },
                )
                return

            existing_lead = await lead_repository.get_by_telegram_message_id(message.id)
            if existing_lead is None:
                lead = await lead_repository.create(
                    telegram_message_id=message.id,
                    score=classification["score"],
                    category=classification["category"],
                    matched_keywords=classification["matched_keywords"],
                )
                logger.info(
                    "telegram lead created",
                    extra={
                        "account_id": account_id,
                        "chat_id": telegram_chat.telegram_id,
                        "message_id": event.id,
                        "score": classification["score"],
                        "category": classification["category"],
                    },
                )
            else:
                logger.debug(
                    "lead already exists for telegram message",
                    extra={
                        "account_id": account_id,
                        "chat_id": telegram_chat.telegram_id,
                        "message_id": event.id,
                    },
                )

            await session.commit()

            if existing_lead is None:
                if self._event_publisher is not None:
                    await self._event_publisher.lead_created(lead)
                if self._auto_reply_scheduler is not None:
                    self._auto_reply_scheduler.schedule(lead.id)

    async def _get_or_create_chat(
        self,
        event: events.NewMessage.Event,
        repository: TelegramChatRepository,
    ):
        telegram_id = int(event.chat_id)
        raw_chat = await event.get_chat()
        title = (
            getattr(raw_chat, "title", None)
            or getattr(raw_chat, "username", None)
            or f"chat_{telegram_id}"
        )
        username = getattr(raw_chat, "username", None)
        chat_type = self._resolve_chat_type(event, raw_chat)

        chat = await repository.get_or_create(
            telegram_id=telegram_id,
            title=title,
            username=username,
            chat_type=chat_type,
        )
        if chat.id is not None and chat.title == title and chat.chat_type == chat_type:
            logger.debug(
                "telegram chat resolved for ingestion",
                extra={
                    "chat_id": telegram_id,
                    "chat_type": chat.chat_type,
                    "username": chat.username,
                },
            )
        return chat

    @staticmethod
    def _extract_text(event: events.NewMessage.Event) -> str | None:
        message = event.message
        text = (message.message or "").strip()
        if text:
            return text
        return None

    @staticmethod
    def _normalize_message_date(event: events.NewMessage.Event):
        message_date = event.message.date
        if message_date.tzinfo is None:
            return message_date.replace(tzinfo=timezone.utc)
        return message_date

    @staticmethod
    def _is_comment(event: events.NewMessage.Event) -> bool:
        return bool(event.is_channel and getattr(event.message, "reply_to", None))

    def _resolve_chat_type(
        self,
        event: events.NewMessage.Event,
        raw_chat: Any,
    ) -> str:
        if self._is_comment(event):
            return "comment"
        if event.is_channel:
            if getattr(raw_chat, "broadcast", False):
                return "channel"
            return "group"
        return "group"
