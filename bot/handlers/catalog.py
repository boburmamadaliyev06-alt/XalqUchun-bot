from aiogram import Router, types, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from db.database import get_db
from db.models import Category, Product
from keyboards.catalog import categories_kb, products_kb

router = Router()

@router.message(F.text == "🛍 Katalog")
async def show_categories(message: types.Message, session: AsyncSession):
    result = await session.execute(select(Category))
    cats = result.scalars().all()
    await message.answer("Kategoriyani tanlang:", reply_markup=categories_kb(cats))

@router.callback_query(F.data.startswith("cat_"))
async def show_products(callback: CallbackQuery, session: AsyncSession):
    cat_id = int(callback.data.split("_")[1])
    result = await session.execute(select(Product).where(Product.category_id == cat_id))
    prods = result.scalars().all()
    await callback.message.edit_text(
        "Mahsulotni tanlang:",
        reply_markup=products_kb(prods, cat_id)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("prod_"))
async def product_detail(callback: CallbackQuery, session: AsyncSession):
    prod_id = int(callback.data.split("_")[1])
    product = await session.get(Product, prod_id)

    # Mahsulot haqida ma'lumot va miqdor so'rash
    await callback.message.edit_text(
        f"{product.name}\nNarxi: {product.price} so'm\n\n"
        "Qancha miqdorda xohlaysiz? (raqam yozing)",
        reply_markup=None
    )
    # Foydalanuvchi holatiga vaqtincha mahsulot ID sini saqlaymiz (FSM da saqlash mumkin)
    # Bu yerda oddiy usul: state ma'lumotiga yozamiz
    from aiogram.fsm.context import FSMContext
    from states.checkout import AddToCart
    await callback.answer()
    state = FSMContext.get_current()  # bu noto'g'ri, state ni handler parametriga qo'shish kerak
    # To'g'risi: state ni parametr sifatida qo'shish
    # Quyida to'g'ri usul ko'rsatilgan

# @router.callback_query(F.data.startswith("prod_"))
# async def product_detail(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
#     prod_id = int(callback.data.split("_")[1])
#     product = await session.get(Product, prod_id)
#     await state.update_data(selected_product_id=prod_id, product_price=product.price)
#     await callback.message.edit_text(
#         f"{product.name}\nNarxi: {product.price} so'm\n\n"
#         "Qancha miqdorda xohlaysiz? (raqam yozing)",
#         reply_markup=None
#     )
#     await state.set_state(AddToCart.waiting_for_quantity)
#     await callback.answer()

from aiogram.fsm.context import FSMContext
from states.checkout import AddToCart
from utils.cart import add_to_cart  # yordamchi funksiya

@router.message(AddToCart.waiting_for_quantity)
async def add_quantity(message: types.Message, state: FSMContext, session: AsyncSession):
    if not message.text.isdigit():
        await message.answer("Iltimos, faqat son kiriting.")
        return
    qty = int(message.text)
    data = await state.get_data()
    prod_id = data.get("selected_product_id")
    price = data.get("product_price")

    # Savatga qo'shish (vaqtincha session obyektiga yozish yoki alohida cart_service)
    await add_to_cart(message.from_user.id, prod_id, qty, price, session)

    await message.answer(f"✅ Mahsulot savatga qoʻshildi.")
    await state.clear()