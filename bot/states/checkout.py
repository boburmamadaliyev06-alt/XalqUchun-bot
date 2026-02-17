from aiogram.fsm.state import State, StatesGroup

class AddToCart(StatesGroup):
    waiting_for_quantity = State()

class Checkout(StatesGroup):
    waiting_for_phone = State()
    waiting_for_location = State()
    confirming = State()

class CustomOrder(StatesGroup):
    waiting_for_products = State()           # mahsulotlarni kiritish
    waiting_for_phone_choice = State()       # telefon tanlash (inline tugma)
    waiting_for_custom_phone = State()       # maxsus raqam kiritish
    waiting_for_location = State()            # joylashuv kiritish
    waiting_for_contact = State()             # kontakt kiritish (ixtiyoriy)