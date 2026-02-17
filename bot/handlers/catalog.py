from aiogram import Router, types, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy import select
import re
from datetime import datetime

from db.database import AsyncSessionLocal
from db.models import Category, Product
from keyboards.catalog import categories_kb, products_kb
from states.checkout import AddToCart, CustomOrder
from utils.cart import add_to_cart
from config import ADMIN_IDS
import logging

router = Router()
logger = logging.getLogger(__name__)

# Kategoriyalarni ko'rsatish
@router.message(F.text == "🛍 Katalog")
async def show_categories(message: types.Message):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Category))
        cats = result.scalars().all()
        if not cats:
            # Kategoriya yo'q bo'lsa ham maxsus buyurtma taklif qilish
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📝 Maxsus buyurtma", callback_data="custom_order")]
            ])
            await message.answer(
                "Hozircha kategoriyalar mavjud emas.\n"
                "Agar o'zingiz istagan mahsulotni buyurtma qilmoqchi bo'lsangiz, quyidagi tugmani bosing.",
                reply_markup=kb
            )
            return
    await message.answer("Kategoriyani tanlang:", reply_markup=categories_kb(cats))

# Kategoriya tanlanganda mahsulotlarni ko'rsatish
@router.callback_query(F.data.startswith("cat_"))
async def show_products(callback: CallbackQuery):
    cat_id = int(callback.data.split("_")[1])
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Product).where(Product.category_id == cat_id))
        prods = result.scalars().all()
    
    if not prods:
        # Kategoriyada mahsulot yo'q, maxsus buyurtma tugmasi bilan
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📝 Maxsus buyurtma", callback_data="custom_order")],
            [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_categories")]
        ])
        await callback.message.edit_text(
            "Bu kategoriyada hozircha mahsulot yo'q.\n"
            "Agar o'zingiz istagan mahsulotni buyurtma qilmoqchi bo'lsangiz, quyidagi tugmani bosing.",
            reply_markup=kb
        )
    else:
        await callback.message.edit_text(
            "Mahsulotni tanlang:",
            reply_markup=products_kb(prods, cat_id)
        )
    await callback.answer()

# Kategoriyalarga qaytish
@router.callback_query(F.data == "back_to_categories")
async def back_to_categories(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Category))
        cats = result.scalars().all()
    await callback.message.edit_text(
        "Kategoriyani tanlang:",
        reply_markup=categories_kb(cats)
    )
    await callback.answer()

# Mahsulot tanlanganda miqdor so'rash
@router.callback_query(F.data.startswith("prod_"))
async def product_detail(callback: CallbackQuery, state: FSMContext):
    prod_id = int(callback.data.split("_")[1])
    async with AsyncSessionLocal() as session:
        product = await session.get(Product, prod_id)
        await state.update_data(selected_product_id=prod_id, product_price=product.price)

    await callback.message.edit_text(
        f"{product.name}\nNarxi: {product.price} so'm\n\n"
        "Qancha miqdorda xohlaysiz? (raqam yozing)",
        reply_markup=None
    )
    await state.set_state(AddToCart.waiting_for_quantity)
    await callback.answer()

# Miqdorni qabul qilish va savatga qo'shish
@router.message(AddToCart.waiting_for_quantity)
async def add_quantity(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Iltimos, faqat son kiriting.")
        return
    qty = int(message.text)
    data = await state.get_data()
    prod_id = data.get("selected_product_id")
    price = data.get("product_price")

    add_to_cart(message.from_user.id, prod_id, qty, price)

    await message.answer(f"✅ Mahsulot savatga qoʻshildi.")
    await state.clear()

# Kategoriya ichida orqaga qaytish
@router.callback_query(F.data.startswith("back_to_cat_"))
async def back_to_category(callback: CallbackQuery):
    cat_id = int(callback.data.split("_")[3])
    await show_products(callback,callback.message, cat_id)

# ========== MAXSUS BUYURTMA QISMI ==========

# Maxsus buyurtma bosilganda
@router.callback_query(F.data == "custom_order")
async def custom_order_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CustomOrder.waiting_for_custom_product)
    await callback.message.edit_text(
        "📝 **Maxsus buyurtma**\n\n"
        "Iltimos, buyurtmangizni quyidagi formatda yozing:\n"
        "`Mahsulot nomi - miqdor birlik`\n\n"
        "**Masalan:**\n"
        "• Olma - 2 kg\n"
        "• Non - 1 dona\n"
        "• Kartoshka - 5 kg\n"
        "• Sut - 2 litr\n\n"
        "Eslatma: Mahsulot nomi va miqdor orasida tire (`-`) bo'lishi shart.",
        parse_mode="Markdown"
    )
    await callback.answer()

# Maxsus buyurtma matnini qabul qilish va tekshirish
@router.message(CustomOrder.waiting_for_custom_product)
async def process_custom_order(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    # Regex: mahsulot nomi (kamida 2 ta harf), tire, miqdor (son), ixtiyoriy bo'sh joy, birlik
    pattern = r'^([A-Za-zА-Яа-я\s\-]{2,})\s*[-–—]\s*(\d+(?:[.,]\d+)?)\s*(kg|dona|litr|gr|gramm|kilogram|gram|l|kg|dona|litr|gram)?$'
    match = re.match(pattern, text, re.IGNORECASE)
    
    if not match:
        # Xatolik: format noto'g'ri
        error_text = (
            "❌ **Xato format!**\n\n"
            "Iltimos, quyidagi qoidalarga amal qiling:\n"
            "• Mahsulot nomi va miqdor orasida `-` belgisi bo'lishi kerak.\n"
            "• Miqdor son bilan yozilishi kerak (masalan: 2, 1.5).\n"
            "• Birlik: kg, dona, litr, gr va h.k.\n\n"
            "**To'g'ri misollar:**\n"
            "Olma - 2 kg\n"
            "Non - 1 dona\n"
            "Kartoshka - 5 kg\n\n"
            "Qaytadan urinib ko'ring:"
        )
        await message.answer(error_text, parse_mode="Markdown")
        # State o'chirilmaydi, foydalanuvchi qayta yozishi mumkin
        return
    
    # Ma'lumotlarni ajratib olish
    product_name = match.group(1).strip()
    quantity_str = match.group(2).replace(',', '.')  # vergulni nuqtaga almashtirish
    try:
        quantity = float(quantity_str)
    except ValueError:
        await message.answer("❌ Miqdor noto'g'ri. Iltimos, son kiriting (masalan: 2, 1.5).")
        return
    
    unit = match.group(3) if match.group(3) else "dona"
    
    # Mahsulot nomining birinchi harfini katta qilish (agar xohlasangiz)
    # product_name = product_name.capitalize()
    
    # Logga yozish
    logger.info(f"Maxsus buyurtma: user_id={message.from_user.id}, product='{product_name}', quantity={quantity} {unit}")
    
    # Ma'lumotlar bazasiga saqlash (agar xohlasangiz)
    try:
        from db.models import CustomOrder  # modelni import qilish
        async with AsyncSessionLocal() as session:
            custom_order = CustomOrder(
                user_id=message.from_user.id,
                product_name=product_name,
                quantity=quantity,
                unit=unit
            )
            session.add(custom_order)
            logger.info(f"Maxsus buyurtma bazaga qo'shildi: user_id={message.from_user.id}, product='{product_name}', quantity={quantity} {unit}")  
            
            await session.commit()
    except Exception as e:
        logger.error(f"Maxsus buyurtmani bazaga saqlashda xato: {e}")
    
    # Adminga xabar yuborish
    admin_text = (
        f"📝 **Maxsus buyurtma**\n\n"
        f"👤 Foydalanuvchi: {message.from_user.full_name} (ID: {message.from_user.id})\n"
        f"📦 Mahsulot: {product_name}\n"
        f"⚖️ Miqdor: {quantity} {unit}\n"
        f"🕒 Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    for admin_id in ADMIN_IDS:
        try:
            await message.bot.send_message(admin_id, admin_text, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Admin {admin_id} ga xabar yuborilmadi: {e}")
    
    # Foydalanuvchiga tasdiqlash
    await message.answer(
        f"✅ **Maxsus buyurtmangiz qabul qilindi!**\n\n"
        f"Mahsulot: {product_name}\n"
        f"Miqdor: {quantity} {unit}\n\n"
        "Tez orada siz bilan bog'lanamiz.",
        parse_mode="Markdown"
    )
    
    await state.clear()
    
    # Asosiy menyuga qaytish (ixtiyoriy)
    from keyboards.main import main_menu
    await message.answer("Asosiy menyu:", reply_markup=main_menu)