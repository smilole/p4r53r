from __future__ import annotations

import logging
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from telethon import TelegramClient, errors

from app.core.config import TelegramSettings
from app.models.enums import TelegramAccountStatus
from app.models.telegram_account import TelegramAccount
from app.repositories.telegram_account import TelegramAccountRepository
from app.services.auto_reply import AutoReplyScheduler
from app.services.message_ingestion import MessageIngestionService
from app.telegram.handlers import register_message_handler

logger = logging.getLogger(__name__)


class TelegramClientManager:
    """Owns the lifecycle of one Telethon client per active Telegram account.

    Instances are created and disposed of by the FastAPI lifespan; no module
    level client or session state is kept, so the manager can be injected and
    tested in isolation.
    """

    def __init__(
        self,
        *,
        settings: TelegramSettings,
        session_factory: async_sessionmaker[AsyncSession],
        event_publisher=None,
        auto_reply_scheduler: AutoReplyScheduler | None = None,
    ) -> None:
        self._settings = settings
        self._session_factory = session_factory
        self._ingestion_service = MessageIngestionService(
            session_factory,
            event_publisher=event_publisher,
            auto_reply_scheduler=auto_reply_scheduler,
        )
        self._clients: dict[int, TelegramClient] = {}

    @property
    def active_client_count(self) -> int:
        return len(self._clients)

    async def start(self) -> None:
        if self._settings.api_id is None or self._settings.api_hash is None:
            logger.warning(
                "telegram api credentials are not configured; client manager disabled"
            )
            return

        accounts = await self._load_active_accounts()
        if not accounts:
            logger.info("no active telegram accounts to start")
            return

        for account in accounts:
            await self._start_account(account)

        logger.info(
            "telegram client manager started",
            extra={"active_clients": self.active_client_count},
        )

    async def stop(self) -> None:
        for account_id, client in list(self._clients.items()):
            try:
                await client.disconnect()
            except Exception:  # noqa: BLE001 - shutdown must not raise
                logger.exception(
                    "failed to disconnect telegram client",
                    extra={"account_id": account_id},
                )
            else:
                await self._set_status(account_id, TelegramAccountStatus.INACTIVE)

        self._clients.clear()
        logger.info("telegram client manager stopped")

    async def send_reply(
        self,
        *,
        account_id: int,
        chat_telegram_id: int,
        reply_to_message_id: int,
        text: str,
    ) -> int:
        client = self._clients.get(account_id)
        if client is None:
            raise RuntimeError(f"telegram account not connected: account_id={account_id}")

        try:
            sent = await client.send_message(
                chat_telegram_id,
                text,
                reply_to=reply_to_message_id,
            )
        except errors.RPCError as error:
            await self.handle_account_error(account_id, error)
            raise

        return cast(int, sent.id)

    async def handle_account_error(self, account_id: int, error: BaseException) -> None:
        """Map a Telethon error to an account status and persist it."""
        if isinstance(error, errors.FloodWaitError):
            logger.warning(
                "telegram flood wait",
                extra={"account_id": account_id, "seconds": error.seconds},
            )
            await self._set_status(account_id, TelegramAccountStatus.FLOOD_WAIT)
        elif isinstance(error, (errors.UnauthorizedError, errors.AuthKeyError)):
            logger.error(
                "telegram account is not authorized",
                extra={"account_id": account_id, "error": str(error)},
            )
            await self._set_status(account_id, TelegramAccountStatus.UNAUTHORIZED)
        else:
            logger.exception(
                "unexpected telegram error",
                extra={"account_id": account_id},
                exc_info=error,
            )
            await self._set_status(account_id, TelegramAccountStatus.ERROR)

    async def _start_account(self, account: TelegramAccount) -> None:
        await self._set_status(account.id, TelegramAccountStatus.CONNECTING)
        client = self._build_client(account)

        try:
            await client.connect()
            if not await client.is_user_authorized():
                logger.error(
                    "telegram account is not authorized",
                    extra={"account_id": account.id},
                )
                await self._set_status(account.id, TelegramAccountStatus.UNAUTHORIZED)
                await client.disconnect()
                return

            register_message_handler(
                client,
                account_id=account.id,
                manager=self,
                ingestion_service=self._ingestion_service,
            )
            self._clients[account.id] = client
            await self._set_status(account.id, TelegramAccountStatus.ACTIVE)
            logger.info(
                "telegram account started",
                extra={"account_id": account.id, "phone": account.phone},
            )
        except Exception as error:  # noqa: BLE001 - a broken account must not abort the rest
            await self.handle_account_error(account.id, error)
            await self._safe_disconnect(account.id, client)

    def _build_client(self, account: TelegramAccount) -> TelegramClient:
        return TelegramClient(
            f"sessions/{account.session_name}",
            self._settings.api_id,
            self._settings.api_hash,
            device_model=self._settings.device_model,
            system_version=self._settings.system_version,
            app_version=self._settings.app_version,
            lang_code=self._settings.lang_code,
            system_lang_code=self._settings.system_lang_code,
        )

    async def _safe_disconnect(self, account_id: int, client: TelegramClient) -> None:
        try:
            await client.disconnect()
        except Exception:  # noqa: BLE001
            logger.exception(
                "failed to disconnect telegram client",
                extra={"account_id": account_id},
            )

    async def _load_active_accounts(self) -> list[TelegramAccount]:
        async with self._session_factory() as session:
            repository = TelegramAccountRepository(session)
            return await repository.list_active()

    async def _set_status(
        self,
        account_id: int,
        status: TelegramAccountStatus,
    ) -> None:
        async with self._session_factory() as session:
            repository = TelegramAccountRepository(session)
            account = await repository.set_status(account_id, status)
            if account is None:
                logger.warning(
                    "telegram account not found while updating status",
                    extra={"account_id": account_id, "status": status.value},
                )
                return
            await session.commit()
