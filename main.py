from aiogram import executor
from bot.loader import dp
from bot.handlers.start import register_start_handlers
from bot.handlers.cart_handlers import register_cart_handlers

register_start_handlers(dp)
register_cart_handlers(dp)

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
