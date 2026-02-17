from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def cart_kb(cart_data: dict, products: dict):
    """
    Savat uchun inline klaviatura
    cart_data: {product_id: {"qty": int, "price": float}}
    products: {product_id: product_name}
    """
    builder = InlineKeyboardBuilder()
    for pid, item in cart_data.items():
        name = products.get(pid, "Noma'lum")
        builder.button(
            text=f"❌ {name} ({item['qty']} dona)",
            callback_data=f"remove_{pid}"
        )
    builder.button(text="✅ Buyurtma berish", callback_data="checkout")
    builder.button(text="⬅️ Orqaga", callback_data="back_to_main")
    builder.adjust(1)
    return builder.as_markup()