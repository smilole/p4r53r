from __future__ import annotations

from app.models.app_settings import AppSettings
from app.repositories.app_settings import AppSettingsRepository


class AppSettingsService:
    def __init__(self, repository: AppSettingsRepository) -> None:
        self.repository = repository

    async def get_settings(self) -> AppSettings:
        return await self.repository.get_settings()

    async def update_settings(self, auto_reply_enabled: bool) -> AppSettings:
        return await self.repository.update_settings(auto_reply_enabled)
