import logging

from telethon import TelegramClient, events
from legacy.config import API_ID, API_HASH, SESSION_NAME
from legacy.db import SessionLocal
from models import Message
from lead_classifier import classify_seo_lead

logger = logging.getLogger(__name__)

client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

@client.on(events.NewMessage)
async def handler(event):
    text = event.raw_text

    if not classify_seo_lead(text):
        return  # ❌ ничего не сохраняем

    chat = await event.get_chat()

    msg = Message(
        chat_id=str(event.chat_id),
        chat_title=getattr(chat, "title", None) or str(event.chat_id),
        text=text,
        lead_status="seo_lead"
    )

    async with SessionLocal() as session:
        session.add(msg)
        await session.commit()

    logger.info("SEO lead detected")


async def start_telegram():
    await client.start()
    await client.run_until_disconnected()
