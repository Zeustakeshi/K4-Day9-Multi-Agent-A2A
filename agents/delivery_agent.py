"""Delivery Agent - compares the actual delivery date against the estimate
and computes, per seller, the carrier handoff variance against that
seller's earliest shipping limit.

Domain access: orders.csv (delivery timestamps), order_items.csv
(shipping_limit_date + seller_id only).
"""
from __future__ import annotations

from typing import Any

from services.delivery_analysis import delivered_late, hours_between, parse_timestamp, seller_handoff_analysis
from services.item_repository import ItemRepository
from services.order_repository import OrderRepository


class DeliveryAgent:
    def __init__(
        self,
        order_repository: OrderRepository | None = None,
        item_repository: ItemRepository | None = None,
    ) -> None:
        self.order_repository = order_repository or OrderRepository()
        self.item_repository = item_repository or ItemRepository()

    def analyze(self, order_id: str) -> dict[str, Any]:
        order = self.order_repository.get_order(order_id)
        if order is None:
            return {
                "order_found": False,
                "delivered_late": None,
                "delivered_at": None,
                "estimated_delivery_at": None,
                "carrier_handoff_at": None,
                "delivery_variance_hours": None,
                "seller_handoff_analysis": [],
                "late_handoff_seller_ids": [],
            }

        items = self.item_repository.get_items(order_id)
        delivered_at = order.get("order_delivered_customer_date") or None
        estimated_at = order.get("order_estimated_delivery_date") or None
        carrier_at = order.get("order_delivered_carrier_date") or None

        handoffs = seller_handoff_analysis(order, items)
        late_handoff_seller_ids = [h["seller_id"] for h in handoffs if h["late_handoff"]]

        return {
            "order_found": True,
            "delivered_late": delivered_late(order),
            "delivered_at": delivered_at,
            "estimated_delivery_at": estimated_at,
            "carrier_handoff_at": carrier_at,
            "delivery_variance_hours": hours_between(
                parse_timestamp(delivered_at), parse_timestamp(estimated_at)
            ),
            "seller_handoff_analysis": handoffs,
            "late_handoff_seller_ids": late_handoff_seller_ids,
        }
