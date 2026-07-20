from sqlalchemy import select

from app.models.app_settings import AppSettings
from app.repositories.base import BaseRepository


class AppSettingsRepository(BaseRepository[AppSettings]):
    model = AppSettings

    async def get_settings(self) -> AppSettings:
        settings = await self.session.scalar(select(AppSettings).limit(1))
        if settings is None:
            settings = await self.create(auto_reply_enabled=False)
        return settings

    async def update_settings(self, auto_reply_enabled: bool) -> AppSettings:
        settings = await self.get_settings()
        return await self.update(settings, auto_reply_enabled=auto_reply_enabled)
