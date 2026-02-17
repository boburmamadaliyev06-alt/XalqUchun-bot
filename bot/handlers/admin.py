from aiogram import Router, types
from aiogram.filters import Command
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from config import ADMIN_IDS
from db.database import get_db
from db.models import Order, OrderItem, Product

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

@router.message(Command("orders"))
async def list_orders(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.answer("Siz admin emassiz!")
        return

    async for session in get_db():
        result = await session.execute(
            select(Order).where(Order.status == "new").options(selectinload(Order.items).selectinload(OrderItem.product))
        )
        orders = result.scalars().all()
        if not orders:
            await message.answer("Yangi buyurtmalar yoʻq.")
            return

        for order in orders:
            text = f"Buyurtma #{order.id}\n"
            text += f"Telefon: {order.phone}\n"
            text += f"Lokatsiya: {order.location_link}\n"
            text += "Mahsulotlar:\n"
            total = 0
            for item in order.items:
                text += f"  {item.product.name} x{item.quantity} = {item.quantity * item.price} so'm\n"
                total += item.quantity * item.price
            text += f"Jami: {total} so'm\n"
            text += f"Vaqt: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n"
            # Buyurtmani bajarilgan deb belgilash tugmasi qo'shish mumkin
            await message.answer(text)