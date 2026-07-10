from __future__ import annotations

import asyncio
from pathlib import Path

from telethon import TelegramClient

from app.core.config import get_settings
from app.database.session import close_database_connection, get_session_factory
from app.models.enums import TelegramAccountStatus
from app.repositories.telegram_account import TelegramAccountRepository


def build_default_session_name(phone: str) -> str:
    digits = "".join(character for character in phone if character.isdigit())
    suffix = digits[-6:] if len(digits) >= 6 else digits or "account"
    return f"session_{suffix}"


def prompt_session_name(default_session_name: str) -> str:
    session_name = input(
        f"Session name [{default_session_name}] (press Enter to use default): "
    ).strip()
    return session_name or default_session_name


async def authorize_telegram_client(phone: str, session_name: str) -> None:
    Path("sessions").mkdir(exist_ok=True)
    settings = get_settings()
    telegram_settings = settings.telegram

    if telegram_settings.api_id is None or telegram_settings.api_hash is None:
        raise RuntimeError("Telegram API credentials are not configured in .env")

    client = TelegramClient(
        f"sessions/{session_name}",
        telegram_settings.api_id,
        telegram_settings.api_hash,
        device_model=telegram_settings.device_model,
        system_version=telegram_settings.system_version,
        app_version=telegram_settings.app_version,
        lang_code=telegram_settings.lang_code,
        system_lang_code=telegram_settings.system_lang_code,
    )

    try:
        await client.start(phone=phone)
    finally:
        await client.disconnect()


async def save_account(phone: str, session_name: str) -> None:
    session_factory = get_session_factory()

    async with session_factory() as session:
        repository = TelegramAccountRepository(session)
        existing_account = await repository.get_by_phone(phone)

        if existing_account is not None:
            print(
                "An account with this phone already exists "
                f"(current session_name: {existing_account.session_name})."
            )
            confirmation = input(
                "Overwrite existing session_name with the new value? [y/N]: "
            ).strip().lower()
            if confirmation not in {"y", "yes"}:
                print("Operation cancelled. Database changes were not applied.")
                return

            await repository.update(
                existing_account,
                session_name=session_name,
                is_active=True,
                status=TelegramAccountStatus.INACTIVE,
            )
        else:
            await repository.create(
                phone=phone,
                session_name=session_name,
                is_active=True,
                status=TelegramAccountStatus.INACTIVE,
            )

        await session.commit()

    print("Account added. Restart backend to connect: docker compose restart backend")


async def main() -> None:
    phone = input("Phone number (+79991234567): ").strip()
    if not phone:
        print("Phone number is required.")
        return

    default_session_name = build_default_session_name(phone)
    session_name = prompt_session_name(default_session_name)
    if not session_name:
        print("Session name is required.")
        return

    try:
        await authorize_telegram_client(phone, session_name)
        await save_account(phone, session_name)
    except Exception as error:  # noqa: BLE001 - CLI should show a friendly error
        print(f"Failed to add Telegram account: {error}")
    finally:
        await close_database_connection()


if __name__ == "__main__":
    asyncio.run(main())
