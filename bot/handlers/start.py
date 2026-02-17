from aiogram import Router, types, F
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

@router.message(F.text == "📞 Biz bilan bogʻlanish")
async def contact_us(message: types.Message):
    await message.answer(
        "Biz bilan bogʻlanish uchun:\n"
        "Admin: @bbm1311\n"
        "Admin telefon: +998958182728\n"
        "Dasturchi: @prodevuzoff\n"
        "Dasturchi telefon:+998918610470\n"
        "Sizning fikr-mulohazalaringiz biz uchun muhim!"
    )