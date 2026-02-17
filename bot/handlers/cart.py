from aiogram import Router, types, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from utils.cart import get_cart, remove_from_cart
from db.models import Product
from db.database import AsyncSessionLocal  # <-- import qo'shildi
from keyboards.cart import cart_kb

router = Router()

@router.message(F.text == "🛒 Savat")
async def show_cart(message: types.Message):
    user_id = message.from_user.id
    cart_data = get_cart(user_id)
    if not cart_data:
        await message.answer("Savat boʻsh.")
        return

    # Yangi session yaratish
    async with AsyncSessionLocal() as session:
        product_ids = list(cart_data.keys())
        result = await session.execute(select(Product).where(Product.id.in_(product_ids)))
        products = {p.id: p.name for p in result.scalars().all()}

    lines = []
    for pid, item in cart_data.items():
        name = products.get(pid, "Noma'lum")
        lines.append(f"{name} x{item['qty']} - {item['qty']*item['price']} so'm")
    text = "Savat:\n" + "\n".join(lines)

    await message.answer(text, reply_markup=cart_kb(cart_data))