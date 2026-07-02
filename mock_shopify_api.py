"""
mock_shopify_api.py
-------------------
Simulates a Shopify store backend for demo purposes.
No real Shopify account or credentials required.

This is the "real" system that agents interact with via tools.
The master API key (SHOPIFY_MASTER_KEY) represents a real Shopify Private App token.

Operations:
  - read_products()  — list all products
  - read_orders()    — list all orders
  - write_order()    — create a new order
  - delete_order()   — delete an order by ID
"""

import os

# Master key — in production this is a real Shopify Private App token
SHOPIFY_MASTER_KEY = os.getenv("SHOPIFY_API_KEY", "mock-shopify-master-key-12345")

# Simulated store data — lives in memory, resets on each script run
_products = [
    {"id": "prod_001", "name": "Running Shoes",  "price": 89.99, "stock": 42},
    {"id": "prod_002", "name": "Yoga Mat",        "price": 34.99, "stock": 15},
    {"id": "prod_003", "name": "Water Bottle",    "price": 19.99, "stock": 88},
]

_orders = [
    {"id": "order_001", "customer": "alice@example.com", "product": "prod_001", "qty": 1, "status": "pending"},
    {"id": "order_002", "customer": "bob@example.com",   "product": "prod_002", "qty": 2, "status": "shipped"},
]


def _authenticate(provided_key: str) -> bool:
    return provided_key == SHOPIFY_MASTER_KEY


def read_products(api_key: str) -> list:
    if not _authenticate(api_key):
        raise PermissionError("Shopify API: invalid key")
    return list(_products)


def read_orders(api_key: str) -> list:
    if not _authenticate(api_key):
        raise PermissionError("Shopify API: invalid key")
    return list(_orders)


def write_order(api_key: str, customer: str, product_id: str, qty: int) -> dict:
    if not _authenticate(api_key):
        raise PermissionError("Shopify API: invalid key")
    new_order = {
        "id": f"order_{len(_orders) + 1:03d}",
        "customer": customer,
        "product": product_id,
        "qty": qty,
        "status": "pending",
    }
    _orders.append(new_order)
    return new_order


def delete_order(api_key: str, order_id: str) -> dict:
    if not _authenticate(api_key):
        raise PermissionError("Shopify API: invalid key")
    for i, order in enumerate(_orders):
        if order["id"] == order_id:
            removed = _orders.pop(i)
            return {"deleted": True, "order": removed}
    return {"deleted": False, "reason": f"Order {order_id} not found"}
