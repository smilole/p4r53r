from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from time import monotonic
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import register_middleware
from app.database.session import (
    check_database_connection,
    close_database_connection,
    get_session_factory,
)
from app.services.auto_reply import AutoReplyService
from app.telegram.manager import TelegramClientManager
from app.websocket.manager import ConnectionManager


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings)

    logger = logging.getLogger(__name__)
    application.state.started_at = datetime.now(timezone.utc)
    application.state.started_at_monotonic = monotonic()

    logger.info("application startup")
    await check_database_connection()
    logger.info("database connection verified")

    session_factory = get_session_factory()
    connection_manager = ConnectionManager()
    application.state.connection_manager = connection_manager

    # AutoReplyService.sender must be a TelegramClientManager, but
    # TelegramClientManager builds its MessageIngestionService (which needs the
    # scheduler) inside __init__, before the manager instance exists. Breaking
    # the cycle: construct AutoReplyService without a sender, hand it to
    # TelegramClientManager as the scheduler, then assign the now-existing
    # manager onto auto_reply_service.sender afterwards.
    auto_reply_service = AutoReplyService(session_factory=session_factory)

    telegram_manager = TelegramClientManager(
        settings=settings.telegram,
        session_factory=session_factory,
        event_publisher=connection_manager,
        auto_reply_scheduler=auto_reply_service,
    )
    auto_reply_service.sender = telegram_manager
    application.state.telegram_manager = telegram_manager
    await telegram_manager.start()

    try:
        yield
    finally:
        await telegram_manager.stop()
        await close_database_connection()
        logger.info("application shutdown")


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    configure_logging(app_settings)

    application = FastAPI(
        title=app_settings.application.app_name,
        debug=app_settings.application.debug,
        version=app_settings.application.version,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.application.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_middleware(application)
    register_exception_handlers(application)

    application.include_router(
        api_router,
        prefix=app_settings.application.api_prefix,
    )
    return application


app = create_app()
