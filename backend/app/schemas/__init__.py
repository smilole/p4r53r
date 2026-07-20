from app.schemas.app_settings import AppSettingsRead, AppSettingsUpdate
from app.schemas.lead import LeadRead, LeadStatusUpdate, TelegramChatRead, TelegramMessageRead
from app.schemas.reply import ReplyCreate, ReplyRead
from app.schemas.reply_template import ReplyTemplateCreate, ReplyTemplateRead, ReplyTemplateUpdate

__all__ = [
    "AppSettingsRead",
    "AppSettingsUpdate",
    "LeadRead",
    "LeadStatusUpdate",
    "ReplyCreate",
    "ReplyRead",
    "ReplyTemplateCreate",
    "ReplyTemplateRead",
    "ReplyTemplateUpdate",
    "TelegramChatRead",
    "TelegramMessageRead",
]
