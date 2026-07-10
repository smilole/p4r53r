import asyncio
import uvicorn

from legacy.api import app
from legacy.db import engine, Base
from telegram_client import start_telegram


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def main():
    await init_db()

    loop = asyncio.get_event_loop()
    loop.create_task(start_telegram())

    config = uvicorn.Config(app, host="0.0.0.0", port=8000)
    server = uvicorn.Server(config)

    await server.serve()


if __name__ == "__main__":
    asyncio.run(main())