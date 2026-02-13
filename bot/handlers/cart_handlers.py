from aiogram import types, Dispatcher
from bot.data.orders_data import ORDERS

# Admin ID ni to'g'ri qo'ying
YOUR_ADMIN_ID = 6684122507

async def user_order(message: types.Message):
    user_id = message.from_user.id

    if user_id not in ORDERS:
        ORDERS[user_id] = {"text": "", "phone": "", "location": ""}

    # Matn yuborilganida
    if message.text and message.text != "Buyurtma berish":
        ORDERS[user_id]["text"] = message.text
        # Telefonni so‘rash
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        kb.add(types.KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True))
        await message.answer("Iltimos, telefon raqamingizni yuboring:", reply_markup=kb)
        return

    # Kontakt yuborilganida
    if message.contact:
        ORDERS[user_id]["phone"] = message.contact.phone_number
        # Joylashuvni so‘rash
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        kb.add(types.KeyboardButton("📍 Joylashuvni yuborish", request_location=True))
        await message.answer("Iltimos, joylashuvingizni yuboring:", reply_markup=kb)
        return

    # Joylashuv yuborilganida
    if message.location:
        lat = message.location.latitude
        lon = message.location.longitude
        ORDERS[user_id]["location"] = f"https://www.google.com/maps?q={lat},{lon}"

    order = ORDERS[user_id]

    # Agar barcha ma'lumotlar to‘liq bo‘lsa
    if all([order["text"], order["phone"], order["location"]]):
        admin_message = (
            f"📩 Yangi buyurtma:\n\n"
            f"Mahsulot va miqdor: {order['text']}\n"
            f"Telefon raqam: {order['phone']}\n"
            f"Joylashuv: [Xaritada ko‘rish]({order['location']})\n\n"
            f"Foydalanuvchi: {message.from_user.full_name}\n"
            f"ID: {message.from_user.id}"
        )
        try:
            await message.bot.send_message(YOUR_ADMIN_ID, admin_message, parse_mode="Markdown")
            await message.answer("Buyurtmangiz qabul qilindi!", reply_markup=types.ReplyKeyboardRemove())
        except Exception as e:
            await message.answer("Xatolik yuz berdi, adminga xabar yuborilmadi.")
            print(f"Adminga xabar yuborishda xato: {e}")

        ORDERS.pop(user_id)

# Handler ro‘yxatga olish
def register_cart_handlers(dp: Dispatcher):
    dp.register_message_handler(
        user_order,
        content_types=types.ContentTypes.ANY
    )
