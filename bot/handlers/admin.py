from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from datetime import datetime
import re

from config import ADMIN_IDS
from db.database import AsyncSessionLocal
from db.models import Order, OrderItem, Product, User
from states.admin import CourierState
import logging

router = Router()
logger = logging.getLogger(__name__)

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

@router.message(Command("orders"))
async def list_orders(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.answer("Siz admin emassiz!")
        return

    async with AsyncSessionLocal() as session:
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
                if item.product_id:
                    name = item.product.name
                    subtotal = item.quantity * item.price
                else:
                    name = item.custom_name or "Maxsus"
                    subtotal = 0  # maxsus mahsulot narxi 0
                text += f"  {name} x{item.quantity} = {subtotal} so'm\n"
                total += subtotal
            text += f"Jami: {total} so'm\n"
            text += f"Vaqt: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n"

            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✅ Tayyor", callback_data=f"admin_ready_{order.id}"),
                 InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"admin_cancel_{order.id}")]
            ])
            await message.answer(text, reply_markup=kb)

@router.callback_query(F.data.startswith("admin_ready_"))
async def admin_ready(callback: CallbackQuery, state: FSMContext):
    order_id = int(callback.data.split("_")[2])
    await state.update_data(order_id=order_id)
    await callback.message.edit_text(
        "Kuryer telefon raqamini kiriting (+998 XX XXX XX XX):"
    )
    await state.set_state(CourierState.waiting_for_courier_phone)
    await callback.answer()

@router.callback_query(F.data.startswith("admin_cancel_"))
async def admin_cancel(callback: CallbackQuery, state: FSMContext):
    order_id = int(callback.data.split("_")[2])
    await state.update_data(order_id=order_id)
    await callback.message.edit_text(
        "Bekor qilish sababini kiriting:"
    )
    await state.set_state(CourierState.waiting_for_cancel_reason)
    await callback.answer()

@router.message(CourierState.waiting_for_courier_phone)
async def courier_phone_received(message: types.Message, state: FSMContext):
    phone = message.text.strip()
    cleaned = re.sub(r'[^\d+]', '', phone)
    if not re.match(r'^\+998\d{9}$', cleaned):
        await message.answer("❌ Noto'g'ri format. Iltimos, +998 XX XXX XX XX formatida kiriting.")
        return
    data = await state.get_data()
    order_id = data['order_id']
    # Tasdiqlash tugmasi
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_courier_{order_id}")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="admin_cancel_action")]
    ])
    await message.answer(
        f"Kuryer raqami: {cleaned}\nTasdiqlaysizmi?",
        reply_markup=kb
    )
    await state.update_data(courier_phone=cleaned)

@router.callback_query(F.data.startswith("confirm_courier_"))
async def confirm_courier(callback: CallbackQuery, state: FSMContext):
    order_id = int(callback.data.split("_")[2])
    data = await state.get_data()
    courier_phone = data['courier_phone']
    async with AsyncSessionLocal() as session:
        order = await session.get(Order, order_id)
        if order:
            order.status = "ready"
            await session.commit()
            user_id = order.user_id
            user = await session.get(User, user_id)
            if user:
                try:
                    await callback.bot.send_message(
                        user.telegram_id,
                        f"✅ Sizning buyurtmangiz tayyor!\n"
                        f"Kuryer telefon raqami: {courier_phone}\n"
                        f"U bilan bog'lanib, yetib kelgan vaqtni bilib olishingiz mumkin."
                    )
                except Exception as e:
                    logger.error(f"Foydalanuvchiga xabar yuborilmadi: {e}")
    await callback.message.edit_text("✅ Buyurtma tayyor deb belgilandi va foydalanuvchiga xabar yuborildi.")
    await state.clear()
    await callback.answer()

@router.message(CourierState.waiting_for_cancel_reason)
async def cancel_reason_received(message: types.Message, state: FSMContext):
    reason = message.text.strip()
    data = await state.get_data()
    order_id = data['order_id']
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_cancel_{order_id}")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="admin_cancel_action")]
    ])
    await message.answer(
        f"Sabab: {reason}\nTasdiqlaysizmi?",
        reply_markup=kb
    )
    await state.update_data(cancel_reason=reason)

@router.callback_query(F.data.startswith("confirm_cancel_"))
async def confirm_cancel(callback: CallbackQuery, state: FSMContext):
    order_id = int(callback.data.split("_")[2])
    data = await state.get_data()
    reason = data['cancel_reason']
    async with AsyncSessionLocal() as session:
        order = await session.get(Order, order_id)
        if order:
            order.status = "cancelled"
            await session.commit()
            user_id = order.user_id
            user = await session.get(User, user_id)
            if user:
                try:
                    await callback.bot.send_message(
                        user.telegram_id,
                        f"❌ Sizning buyurtmangiz bekor qilindi.\nSabab: {reason}"
                    )
                except Exception as e:
                    logger.error(f"Foydalanuvchiga xabar yuborilmadi: {e}")
    await callback.message.edit_text("✅ Buyurtma bekor qilindi va foydalanuvchiga xabar yuborildi.")
    await state.clear()
    await callback.answer()

@router.callback_query(F.data == "admin_cancel_action")
async def admin_cancel_action(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Amal bekor qilindi.")
    await callback.answer()