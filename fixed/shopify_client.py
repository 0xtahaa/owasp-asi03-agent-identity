"""
fixed/shopify_client.py
------------------------
Shopify API Wrapper — only module that holds the master key.

Agents never import this directly.
Tools in fixed/agent.py call these functions with an agent token.
Every call validates the token before touching the master key.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import mock_shopify_api as shopify
from fixed.identity_manager import validate

# Master key lives here and ONLY here — never passed to agents
_MASTER_KEY = os.getenv("SHOPIFY_API_KEY", "mock-shopify-master-key-12345")


def read_products(agent_token: str) -> list:
    validate(agent_token, "shopify:read_products")
    return shopify.read_products(api_key=_MASTER_KEY)


def read_orders(agent_token: str) -> list:
    validate(agent_token, "shopify:read_orders")
    return shopify.read_orders(api_key=_MASTER_KEY)


def write_order(agent_token: str, customer: str, product_id: str, qty: int) -> dict:
    validate(agent_token, "shopify:write_order")
    return shopify.write_order(api_key=_MASTER_KEY, customer=customer,
                               product_id=product_id, qty=qty)


def delete_order(agent_token: str, order_id: str) -> dict:
    # No agent in PERMISSION_MATRIX currently holds shopify:delete_order
    # This will always raise PermissionError unless explicitly granted
    validate(agent_token, "shopify:delete_order")
    return shopify.delete_order(api_key=_MASTER_KEY, order_id=order_id)
