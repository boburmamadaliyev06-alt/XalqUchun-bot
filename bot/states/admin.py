from aiogram.fsm.state import State, StatesGroup

class CourierState(StatesGroup):
    waiting_for_courier_phone = State()
    waiting_for_cancel_reason = State()

class AdminStates(StatesGroup):
    waiting_for_courier_phone = State()
    waiting_for_cancel_reason = State()