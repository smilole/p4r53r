from fastapi import FastAPI
from db import SessionLocal
from models import Message
from sqlalchemy import select

app = FastAPI()


@app.get("/leads")
async def get_leads():
    async with SessionLocal() as session:
        result = await session.execute(
            select(Message).order_by(Message.id.desc())
        )
        messages = result.scalars().all()

        return [
            {
                "id": m.id,
                "chat_title": m.chat_title,
                "text": m.text,
                "status": m.lead_status
            }
            for m in messages
        ]