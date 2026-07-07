from functools import lru_cache
from typing import Any

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


COMMON_SETTINGS_CONFIG = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    case_sensitive=False,
    extra="ignore",
)


class ApplicationSettings(BaseSettings):
    app_name: str = Field("Telegram Leads CRM", validation_alias="APP_NAME")
    app_env: str = Field("local", validation_alias="APP_ENV")
    debug: bool = Field(False, validation_alias="DEBUG")
    api_prefix: str = Field("", validation_alias="API_PREFIX")
    host: str = Field("0.0.0.0", validation_alias="HOST")
    port: int = Field(8000, validation_alias="PORT")
    cors_origins: str = Field(
        "http://localhost:5173",
        validation_alias=AliasChoices("CORS_ORIGINS", "BACKEND_CORS_ORIGINS"),
    )
    version: str = Field("0.1.0", validation_alias="VERSION")

    model_config = COMMON_SETTINGS_CONFIG

    @field_validator("api_prefix")
    @classmethod
    def normalize_api_prefix(cls, value: str) -> str:
        if not value:
            return ""

        prefix = value if value.startswith("/") else f"/{value}"
        return prefix.rstrip("/")

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


class DatabaseSettings(BaseSettings):
    database_url: str = Field(..., validation_alias="DATABASE_URL")
    pool_size: int = Field(5, validation_alias="POOL_SIZE")
    max_overflow: int = Field(10, validation_alias="MAX_OVERFLOW")
    pool_timeout: int = Field(30, validation_alias="POOL_TIMEOUT")

    model_config = COMMON_SETTINGS_CONFIG


class TelegramSettings(BaseSettings):
    api_id: int | None = Field(None, validation_alias="API_ID")
    api_hash: str | None = Field(None, validation_alias="API_HASH")
    session_name: str = Field("telegram_leads", validation_alias="SESSION_NAME")
    device_model: str = Field("Desktop", validation_alias="DEVICE_MODEL")
    system_version: str = Field("Windows", validation_alias="SYSTEM_VERSION")
    app_version: str = Field("1.0", validation_alias="APP_VERSION")
    lang_code: str = Field("en", validation_alias="LANG_CODE")
    system_lang_code: str = Field("en", validation_alias="SYSTEM_LANG_CODE")

    model_config = COMMON_SETTINGS_CONFIG

    @field_validator("api_id", "api_hash", mode="before")
    @classmethod
    def empty_string_to_none(cls, value: Any) -> Any:
        if value == "":
            return None
        return value


class LoggingSettings(BaseSettings):
    level: str = Field("INFO", validation_alias="LOG_LEVEL")

    model_config = COMMON_SETTINGS_CONFIG

    @field_validator("level")
    @classmethod
    def normalize_level(cls, value: str) -> str:
        return value.upper()


class FrontendSettings(BaseSettings):
    url: str = Field("http://localhost:5173", validation_alias="FRONTEND_URL")

    model_config = COMMON_SETTINGS_CONFIG


class Settings(BaseSettings):
    application: ApplicationSettings = Field(default_factory=ApplicationSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    telegram: TelegramSettings = Field(default_factory=TelegramSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    frontend: FrontendSettings = Field(default_factory=FrontendSettings)

    model_config = COMMON_SETTINGS_CONFIG

    @property
    def app_name(self) -> str:
        return self.application.app_name

    @property
    def app_env(self) -> str:
        return self.application.app_env

    @property
    def database_url(self) -> str:
        return self.database.database_url

    @property
    def cors_origins(self) -> list[str]:
        return self.application.cors_origin_list


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
