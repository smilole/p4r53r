from __future__ import annotations

from app.models.lead import Lead
from app.repositories.reply_template import ReplyTemplateRepository


class SafeFormatDict(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


class ReplyGenerationService:
    def __init__(self, repository: ReplyTemplateRepository) -> None:
        self.repository = repository

    async def generate_variants(self, lead: Lead) -> list[str]:
        templates = await self.repository.list_active()
        context = SafeFormatDict(
            sender_name=(
                lead.telegram_message.sender_first_name
                or lead.telegram_message.sender_username
                or "коллега"
            ),
            chat_title=lead.telegram_message.chat.title,
            category=lead.category or "",
        )
        return [template.body.format_map(context) for template in templates]
