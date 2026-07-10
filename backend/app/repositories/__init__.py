from app.repositories.lead import LeadRepository
from app.repositories.reply import ReplyRepository
from app.repositories.reply_template import ReplyTemplateRepository
from app.repositories.telegram_account import TelegramAccountRepository
from app.repositories.telegram_chat import TelegramChatRepository
from app.repositories.telegram_message import TelegramMessageRepository

__all__ = [
    "LeadRepository",
    "ReplyRepository",
    "ReplyTemplateRepository",
    "TelegramAccountRepository",
    "TelegramChatRepository",
    "TelegramMessageRepository",
]
