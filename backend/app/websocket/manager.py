from __future__ import annotations

import logging

from fastapi import WebSocket

from app.models.lead import Lead
from app.schemas.lead import LeadRead
from app.services.lead_events import LeadEventPublisher

logger = logging.getLogger(__name__)


class ConnectionManager(LeadEventPublisher):
    def __init__(self) -> None:
        self._active_connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._active_connections.discard(websocket)

    async def lead_created(self, lead: Lead) -> None:
        payload = {
            "event": "lead_created",
            "data": LeadRead.model_validate(lead).model_dump(mode="json"),
        }
        await self._broadcast(payload)

    async def _broadcast(self, payload: dict[str, object]) -> None:
        disconnected: list[WebSocket] = []

        for websocket in tuple(self._active_connections):
            try:
                await websocket.send_json(payload)
            except Exception:  # noqa: BLE001 - disconnected client must not abort broadcast
                logger.warning("failed to send websocket event to lead subscriber", exc_info=True)
                disconnected.append(websocket)

        for websocket in disconnected:
            self.disconnect(websocket)
