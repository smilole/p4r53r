from __future__ import annotations

from app.models.reply_template import ReplyTemplate
from app.repositories.reply_template import ReplyTemplateRepository


class ReplyTemplateNotFoundError(Exception):
    def __init__(self, template_id: int) -> None:
        self.template_id = template_id
        super().__init__(f"Reply template with id={template_id} not found")


class ReplyTemplateService:
    def __init__(self, repository: ReplyTemplateRepository) -> None:
        self.repository = repository

    async def list_templates(self) -> list[ReplyTemplate]:
        return await self.repository.list_all()

    async def get_template(self, template_id: int) -> ReplyTemplate:
        template = await self.repository.get(template_id)
        if template is None:
            raise ReplyTemplateNotFoundError(template_id)
        return template

    async def create_template(self, name: str, body: str) -> ReplyTemplate:
        return await self.repository.create(name=name, body=body)

    async def update_template(
        self,
        template_id: int,
        name: str,
        body: str,
        is_active: bool,
    ) -> ReplyTemplate:
        template = await self.get_template(template_id)
        return await self.repository.update(
            template,
            name=name,
            body=body,
            is_active=is_active,
        )

    async def delete_template(self, template_id: int) -> None:
        template = await self.get_template(template_id)
        await self.repository.delete(template)
