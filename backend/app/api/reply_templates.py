from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_reply_template_service
from app.schemas.reply_template import (
    ReplyTemplateCreate,
    ReplyTemplateRead,
    ReplyTemplateUpdate,
)
from app.services.reply_template import ReplyTemplateNotFoundError, ReplyTemplateService

router = APIRouter(prefix="/reply-templates", tags=["reply-templates"])


@router.get("")
async def list_reply_templates(
    reply_template_service: ReplyTemplateService = Depends(get_reply_template_service),
) -> list[ReplyTemplateRead]:
    templates = await reply_template_service.list_templates()
    return [ReplyTemplateRead.model_validate(template) for template in templates]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_reply_template(
    payload: ReplyTemplateCreate,
    reply_template_service: ReplyTemplateService = Depends(get_reply_template_service),
) -> ReplyTemplateRead:
    template = await reply_template_service.create_template(
        name=payload.name,
        body=payload.body,
    )
    return ReplyTemplateRead.model_validate(template)


@router.patch("/{template_id}")
async def update_reply_template(
    template_id: int,
    payload: ReplyTemplateUpdate,
    reply_template_service: ReplyTemplateService = Depends(get_reply_template_service),
) -> ReplyTemplateRead:
    try:
        template = await reply_template_service.update_template(
            template_id=template_id,
            name=payload.name,
            body=payload.body,
            is_active=payload.is_active,
        )
    except ReplyTemplateNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return ReplyTemplateRead.model_validate(template)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reply_template(
    template_id: int,
    reply_template_service: ReplyTemplateService = Depends(get_reply_template_service),
) -> Response:
    try:
        await reply_template_service.delete_template(template_id)
    except ReplyTemplateNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
