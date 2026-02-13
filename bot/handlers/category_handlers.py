from aiogram import types, Dispatcher

YOUR_ADMIN_ID = 6684122507  # Admin Telegram ID sini shu yerga qo'ying

# Tugmani bosganda foydalanuvchiga matn yozishni so'rash
async def checkout_callback(call: types.CallbackQuery):
    await call.message.answer(
        "Buyurtmangizni yozib yuboring:\n"
        "- Mahsulot nomi va miqdor\n\n"
        "Shuningdek, telefon raqamingiz va joylashuvingizni yuborishingiz mumkin."
    )
    await call.answer()

# Foydalanuvchidan matn kelganda adminga yuborish
async def user_order(message: types.Message):
    text = f"📩 Yangi buyurtma:\n\n{message.text}\n\n" \
           f"Foydalanuvchi: {message.from_user.full_name}\n" \
           f"ID: {message.from_user.id}"
    await message.bot.send_message(YOUR_ADMIN_ID, text)
    await message.answer("Buyurtmangiz qabul qilindi! Tez orada siz bilan bog‘lanamiz.")

def register_cart_handlers(dp: Dispatcher):
    dp.register_callback_query_handler(checkout_callback, lambda c: c.data == "checkout")
    dp.register_message_handler(user_order, content_types=types.ContentType.TEXT)
