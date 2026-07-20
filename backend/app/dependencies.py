from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.database.session import get_db_session
from app.repositories.app_settings import AppSettingsRepository
from app.repositories.lead import LeadRepository
from app.repositories.reply import ReplyRepository
from app.repositories.reply_template import ReplyTemplateRepository
from app.services.app_settings import AppSettingsService
from app.services.lead import LeadService
from app.services.reply_generation import ReplyGenerationService
from app.services.reply_sending import ReplySendingService
from app.services.reply_template import ReplyTemplateService

if TYPE_CHECKING:
    from app.telegram.manager import TelegramClientManager


def get_app_settings() -> Settings:
    return get_settings()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db_session():
        yield session


def get_lead_service(
    session: AsyncSession = Depends(get_session),
) -> LeadService:
    return LeadService(
        LeadRepository(session),
        ReplyRepository(session),
    )


def get_reply_template_service(
    session: AsyncSession = Depends(get_session),
) -> ReplyTemplateService:
    return ReplyTemplateService(ReplyTemplateRepository(session))


def get_reply_generation_service(
    session: AsyncSession = Depends(get_session),
) -> ReplyGenerationService:
    return ReplyGenerationService(ReplyTemplateRepository(session))


def get_reply_sending_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> ReplySendingService:
    return ReplySendingService(
        LeadRepository(session),
        sender=request.app.state.telegram_manager,
    )


def get_telegram_manager(request: Request) -> "TelegramClientManager":
    return request.app.state.telegram_manager


def get_app_settings_service(
    session: AsyncSession = Depends(get_session),
) -> AppSettingsService:
    return AppSettingsService(AppSettingsRepository(session))
