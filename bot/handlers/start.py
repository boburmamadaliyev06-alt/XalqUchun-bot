from aiogram import Router, types
from aiogram.filters import Command
from keyboards.main import main_menu

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! Xush kelibsiz.\n"
        "Buyurtma berish uchun quyidagi tugmalardan foydalaning.",
        reply_markup=main_menu
    )