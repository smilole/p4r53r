from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.manager import ConnectionManager

router = APIRouter()


@router.websocket("/ws/leads")
async def leads_websocket(websocket: WebSocket) -> None:
    manager = websocket.app.state.connection_manager
    if not isinstance(manager, ConnectionManager):
        raise RuntimeError("connection manager is not configured")

    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
