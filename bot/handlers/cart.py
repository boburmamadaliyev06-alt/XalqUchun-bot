from aiogram import Router, types, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from utils.cart import get_cart, remove_from_cart
from db.models import Product
from keyboards.cart import cart_kb

router = Router()

@router.message(F.text == "🛒 Savat")
async def show_cart(message: types.Message, session: AsyncSession):
    user_id = message.from_user.id
    cart_data = get_cart(user_id)
    if not cart_data:
        await message.answer("Savat boʻsh.")
        return

    # Mahsulot nomlarini olish
    product_ids = list(cart_data.keys())
    result = await session.execute(select(Product).where(Product.id.in_(product_ids)))
    products = {p.id: p.name for p in result.scalars().all()}

    lines = []
    for pid, item in cart_data.items():
        name = products.get(pid, "Noma'lum")
        lines.append(f"{name} x{item['qty']} - {item['qty']*item['price']} so'm")
    text = "Savat:\n" + "\n".join(lines)

    await message.answer(text, reply_markup=cart_kb(cart_data))

@router.callback_query(F.data.startswith("remove_"))
async def remove_item(callback: CallbackQuery):
    pid = int(callback.data.split("_")[1])
    remove_from_cart(callback.from_user.id, pid)
    await callback.answer("Mahsulot olib tashlandi")
    await show_cart(callback.message)  # qayta ko'rsatish