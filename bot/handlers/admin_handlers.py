from aiogram import types, Dispatcher
from bot.products.orders import get_orders

ADMIN_ID = 6684122507  # O'zingizning Telegram ID

async def view_orders(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Siz admin emassiz!")
        return
    all_orders = get_orders()
    if not all_orders:
        await message.answer("Hozircha buyurtmalar yo‘q.")
        return
    text = "Buyurtmalar:\n\n"
    for o in all_orders:
        text += (
            f"User ID: {o['user_id']}\n"
            f"Mahsulotlar: {', '.join([f'{k} x{o[k]}' for k in o['products']])}\n"
            f"Jami: {o['total']} so'm\n"
            f"Vaqt: {o['time']}\n\n"
        )
    await message.answer(text)

def register_admin_handlers(dp: Dispatcher):
    dp.register_message_handler(view_orders, commands=["orders"])
