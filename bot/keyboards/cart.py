from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def cart_kb(cart_items):
    builder = InlineKeyboardBuilder()
    for item in cart_items:
        builder.button(text=f"❌ {item.product.name} ({item.quantity} dona)", callback_data=f"remove_{item.product.id}")
    builder.button(text="✅ Buyurtma berish", callback_data="checkout")
    builder.button(text="⬅️ Orqaga", callback_data="back_to_main")
    builder.adjust(1)
    return builder.as_markup()