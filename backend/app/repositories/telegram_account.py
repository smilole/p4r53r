from sqlalchemy import select

from app.models.enums import TelegramAccountStatus
from app.models.telegram_account import TelegramAccount
from app.repositories.base import BaseRepository


class TelegramAccountRepository(BaseRepository[TelegramAccount]):
    model = TelegramAccount

    async def get_by_phone(self, phone: str) -> TelegramAccount | None:
        result = await self.session.scalar(
            select(TelegramAccount).where(TelegramAccount.phone == phone)
        )
        return result

    async def list_active(self) -> list[TelegramAccount]:
        result = await self.session.scalars(
            select(TelegramAccount).where(TelegramAccount.is_active.is_(True))
        )
        return list(result)

    async def set_status(
        self,
        account_id: int,
        status: TelegramAccountStatus,
    ) -> TelegramAccount | None:
        account = await self.get(account_id)
        if account is None:
            return None

        return await self.update(account, status=status)
