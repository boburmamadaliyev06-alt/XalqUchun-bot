from aiogram import types, Dispatcher
from bot.data.products import PRODUCTS
from bot.products.cart import add_to_cart

user_state = {}

async def product_callback(call: types.CallbackQuery):
    _, category, product = call.data.split("_")
    price = PRODUCTS[category][product]

    user_state[call.from_user.id] = (product, price)

    await call.message.answer(
        f"{product}\nNarxi: {price} so‘m\n\nMiqdorini yozing:"
    )
    await call.answer()

async def quantity_handler(message: types.Message):
    if not message.text.isdigit():
        return

    user_id = message.from_user.id
    if user_id not in user_state:
        return

    product, price = user_state[user_id]
    qty = int(message.text)

    add_to_cart(user_id, product, price, qty)

    await message.answer(
        f"✅ {product} ({qty} dona) savatga qo‘shildi"
    )

    del user_state[user_id]

def register_product_handlers(dp: Dispatcher):
    dp.register_callback_query_handler(
        product_callback,
        lambda c: c.data.startswith("prod_")
    )
    dp.register_message_handler(quantity_handler)
