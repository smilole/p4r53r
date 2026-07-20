from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import get_app_settings_service
from app.schemas.app_settings import AppSettingsRead, AppSettingsUpdate
from app.services.app_settings import AppSettingsService

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
async def get_settings(
    app_settings_service: AppSettingsService = Depends(get_app_settings_service),
) -> AppSettingsRead:
    settings = await app_settings_service.get_settings()
    return AppSettingsRead.model_validate(settings)


@router.patch("")
async def update_settings(
    payload: AppSettingsUpdate,
    app_settings_service: AppSettingsService = Depends(get_app_settings_service),
) -> AppSettingsRead:
    settings = await app_settings_service.update_settings(payload.auto_reply_enabled)
    return AppSettingsRead.model_validate(settings)
