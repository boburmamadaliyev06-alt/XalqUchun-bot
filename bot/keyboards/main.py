from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Asosiy menyu
main_menu = InlineKeyboardMarkup(row_width=1)
main_menu.add(
    InlineKeyboardButton("✅ Buyurtma berish", callback_data="checkout")
)
