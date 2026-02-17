# Bu fayl utils/cart.py
from typing import Dict, List
from db.models import Product

# {user_id: {product_id: {"qty": int, "price": float}}}
carts: Dict[int, Dict[int, Dict]] = {}

def add_to_cart(user_id: int, product_id: int, qty: int, price: float):
    if user_id not in carts:
        carts[user_id] = {}
    if product_id in carts[user_id]:
        carts[user_id][product_id]["qty"] += qty
    else:
        carts[user_id][product_id] = {"qty": qty, "price": price}

def get_cart(user_id: int) -> Dict[int, Dict]:
    return carts.get(user_id, {})

def remove_from_cart(user_id: int, product_id: int):
    if user_id in carts and product_id in carts[user_id]:
        del carts[user_id][product_id]

def clear_cart(user_id: int):
    if user_id in carts:
        del carts[user_id]