import asyncio
from datetime import datetime
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from db.database import engine
from db.base import Base
from handlers import start, catalog, cart, checkout, admin
from config import ADMIN_IDS
from aiogram.types import Update
from aiogram.types import ErrorEvent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot yaratish (to'g'rilangan qism)
bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
dp = Dispatcher(storage=MemoryStorage())

async def Admin_info_message(text: str):
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, text)
        except Exception as e:
            logger.error(f"Admin {admin_id} ga xabar yuborishda xato: {e}")

async def on_startup():
    # Ma'lumotlar bazasini yaratish
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await Admin_info_message(f"✅ Bot ishga tushdi:{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Bot ishga tushdi...")

async def stop_bot():
    print("Bot to'xtadi...")
    await Admin_info_message(f"✅ Bot to'xtadi:{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    await bot.session.close()
    await engine.dispose()
    await dp.storage.close()
        

async def main():
    # Routerlarni ulash
    dp.include_router(start.router)
    dp.include_router(catalog.router)
    dp.include_router(cart.router)
    dp.include_router(checkout.router)
    dp.include_router(admin.router)

    # Bot ishga tushganda bazani yaratish
    dp.startup.register(on_startup)
    dp.shutdown.register(stop_bot)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())