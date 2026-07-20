from fastapi import APIRouter

from app.api.app_settings import router as app_settings_router
from app.api.health import router as health_router
from app.api.leads import router as leads_router
from app.api.reply_templates import router as reply_templates_router
from app.websocket.router import router as websocket_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(leads_router)
api_router.include_router(reply_templates_router)
api_router.include_router(app_settings_router)
api_router.include_router(websocket_router)
api_router.include_router(leads_router)
api_router.include_router(reply_templates_router)
api_router.include_router(websocket_router)

api_router.include_router(reply_templates_router)
api_router.include_router(websocket_router)

api_router.include_router(websocket_router)
api_router.include_router(leads_router)
api_router.include_router(reply_templates_router)
api_router.include_router(websocket_router)

