"""Order & Product Agent - validates the order and reports items, sellers,
item/freight totals, and product/category context.

Domain access: orders.csv, order_items.csv, sellers.csv, products.csv.
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from services.item_repository import ItemRepository
from services.order_repository import OrderRepository
from services.product_repository import ProductRepository
from shared.constants import MAX_CATEGORY_NAMES, MAX_ITEM_IDS, MAX_PRODUCT_IDS, MAX_SELLER_IDS

MONEY_STEP = Decimal("0.01")


def _money(value: Decimal) -> float:
    return float(value.quantize(MONEY_STEP, rounding=ROUND_HALF_UP))


def _unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


class OrderProductAgent:
    def __init__(
        self,
        order_repository: OrderRepository | None = None,
        item_repository: ItemRepository | None = None,
        product_repository: ProductRepository | None = None,
    ) -> None:
        self.order_repository = order_repository or OrderRepository()
        self.item_repository = item_repository or ItemRepository()
        self.product_repository = product_repository or ProductRepository()

    def analyze(self, order_id: str) -> dict[str, Any]:
        order = self.order_repository.get_order(order_id)
        if order is None:
            return {
                "order_found": False,
                "order": None,
                "order_status": None,
                "item_ids": [],
                "seller_ids": [],
                "all_seller_ids": [],
                "item_total_brl": 0.0,
                "freight_total_brl": 0.0,
                "item_count": 0,
                "product_ids": [],
                "category_names": [],
                "category_count": 0,
            }

        items = self.item_repository.get_items(order_id)
        item_total = sum((Decimal(item.get("price") or "0") for item in items), Decimal("0"))
        freight_total = sum(
            (Decimal(item.get("freight_value") or "0") for item in items), Decimal("0")
        )

        all_item_ids = [f'{order_id}:{item["order_item_id"]}' for item in items]
        all_seller_ids = _unique([item["seller_id"] for item in items])
        # A seller ID is only valid evidence when it exists in sellers.csv.
        known_seller_ids = [
            seller_id
            for seller_id in all_seller_ids
            if self.item_repository.get_seller(seller_id) is not None
        ]

        product_ids: list[str] = []
        category_names: list[str] = []
        for item in items:
            product_id = item.get("product_id")
            if product_id and product_id not in product_ids:
                product_ids.append(product_id)
            category = self.product_repository.get_category_name(product_id) if product_id else None
            if category and category not in category_names:
                category_names.append(category)

        return {
            "order_found": True,
            "order": order,
            "order_status": order.get("order_status"),
            "item_ids": all_item_ids[:MAX_ITEM_IDS],
            "seller_ids": known_seller_ids[:MAX_SELLER_IDS],
            "all_seller_ids": known_seller_ids,
            "item_total_brl": _money(item_total),
            "freight_total_brl": _money(freight_total),
            "item_count": len(items),
            "product_ids": product_ids[:MAX_PRODUCT_IDS],
            "category_names": category_names[:MAX_CATEGORY_NAMES],
            "category_count": len(category_names),
        }
