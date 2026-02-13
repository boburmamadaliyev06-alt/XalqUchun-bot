from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def cart_keyboard(products: list):
    keyboard = InlineKeyboardMarkup(row_width=1)
    for p in products:
        keyboard.add(InlineKeyboardButton(f"❌ {p}", callback_data=f"remove_{p}"))
    keyboard.add(
        InlineKeyboardButton("✅ Buyurtma berish", callback_data="checkout"),
        InlineKeyboardButton("⬅️ Orqaga", callback_data="back")
    )
    return keyboard
