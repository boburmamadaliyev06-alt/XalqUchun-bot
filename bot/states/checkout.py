from aiogram.fsm.state import State, StatesGroup

class AddToCart(StatesGroup):
    waiting_for_quantity = State()

class Checkout(StatesGroup):
    waiting_for_phone = State()
    waiting_for_location = State()
    confirming = State()

class CustomOrder(StatesGroup):
    waiting_for_custom_product = State()