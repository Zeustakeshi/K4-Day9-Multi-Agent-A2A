"""Customer Agent - resolves customer identity and cross-order history.

Domain access: customers.csv, orders.csv (customer_id/order_id join only).
"""
from __future__ import annotations

from typing import Any

from services.customer_repository import CustomerRepository
from services.order_repository import OrderRepository
from shared.constants import MAX_RELATED_ORDER_IDS


class CustomerAgent:
    def __init__(
        self,
        customer_repository: CustomerRepository | None = None,
        order_repository: OrderRepository | None = None,
    ) -> None:
        self.customer_repository = customer_repository or CustomerRepository()
        self.order_repository = order_repository or OrderRepository()

    def analyze(self, order_id: str) -> dict[str, Any]:
        order = self.order_repository.get_order(order_id)
        if order is None:
            return {"customer_unique_id": None, "related_order_ids": [], "has_repeat_customer": False}

        customer = self.customer_repository.get_customer(order["customer_id"])
        if customer is None:
            return {"customer_unique_id": None, "related_order_ids": [], "has_repeat_customer": False}

        customer_unique_id = customer["customer_unique_id"]
        related_order_ids = self.customer_repository.get_related_order_ids(customer_unique_id, order_id)
        return {
            "customer_unique_id": customer_unique_id,
            "related_order_ids": related_order_ids[:MAX_RELATED_ORDER_IDS],
            "has_repeat_customer": bool(related_order_ids),
        }
