import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from db.database import engine
from db.base import Base
from handlers import start, catalog, cart, checkout, admin

logging.basicConfig(level=logging.INFO)

async def on_startup():
    # Ma'lumotlar bazasini yaratish
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Bot ishga tushdi...")

async def main():
    # Bot yaratish (to'g'rilangan qism)
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Routerlarni ulash
    dp.include_router(start.router)
    dp.include_router(catalog.router)
    dp.include_router(cart.router)
    dp.include_router(checkout.router)
    dp.include_router(admin.router)

    # Bot ishga tushganda bazani yaratish
    dp.startup.register(on_startup)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())