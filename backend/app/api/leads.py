from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import (
    get_lead_service,
    get_reply_generation_service,
    get_reply_sending_service,
)
from app.models.enums import LeadStatus
from app.schemas.lead import LeadRead, LeadStatusUpdate
from app.schemas.reply import ReplyCreate, ReplyRead
from app.services.lead import LeadNotFoundError, LeadService
from app.services.reply_generation import ReplyGenerationService
from app.services.reply_sending import ReplySendingService

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("")
async def list_leads(
    lead_status: LeadStatus | None = None,
    offset: int = 0,
    limit: int = 100,
    lead_service: LeadService = Depends(get_lead_service),
) -> list[LeadRead]:
    leads = await lead_service.list_leads(status=lead_status, offset=offset, limit=limit)
    return [LeadRead.model_validate(lead) for lead in leads]


@router.get("/{lead_id}")
async def get_lead(
    lead_id: int,
    lead_service: LeadService = Depends(get_lead_service),
) -> LeadRead:
    try:
        lead = await lead_service.get_lead(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return LeadRead.model_validate(lead)


@router.get("/{lead_id}/replies")
async def get_replies(
    lead_id: int,
    lead_service: LeadService = Depends(get_lead_service),
) -> list[ReplyRead]:
    try:
        replies = await lead_service.get_replies(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return [ReplyRead.model_validate(reply) for reply in replies]


@router.post("/{lead_id}/generate-replies")
async def generate_replies(
    lead_id: int,
    lead_service: LeadService = Depends(get_lead_service),
    reply_generation_service: ReplyGenerationService = Depends(get_reply_generation_service),
) -> list[str]:
    try:
        lead = await lead_service.get_lead(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return await reply_generation_service.generate_variants(lead)


@router.post("/{lead_id}/replies", status_code=status.HTTP_201_CREATED)
async def send_reply(
    lead_id: int,
    payload: ReplyCreate,
    reply_sending_service: ReplySendingService = Depends(get_reply_sending_service),
) -> ReplyRead:
    try:
        reply = await reply_sending_service.send_reply(lead_id, payload.text)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    return ReplyRead.model_validate(reply)


@router.patch("/{lead_id}/status")
async def update_lead_status(
    lead_id: int,
    payload: LeadStatusUpdate,
    lead_service: LeadService = Depends(get_lead_service),
) -> LeadRead:
    try:
        lead = await lead_service.update_status(lead_id, payload.status)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return LeadRead.model_validate(lead)


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: int,
    lead_service: LeadService = Depends(get_lead_service),
) -> Response:
    try:
        await lead_service.delete_lead(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
