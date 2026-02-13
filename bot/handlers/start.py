from aiogram import types, Dispatcher
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_menu = ReplyKeyboardMarkup(resize_keyboard=True)
main_menu.add(KeyboardButton("Buyurtma berish"))

async def cmd_start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! 👋\n\n"
        "Xush kelibsiz *Xalq uchun* botiga!\n"
        "Buyurtma berish tugmasini bosing.",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

def register_start_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_start, commands=["start"])
