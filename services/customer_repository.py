"""Read-only access to Olist customers and cross-order customer history.

Every Olist ``customer_id`` represents a single order, so ``orders.csv`` and
``customers.csv`` are joined once to build two reverse indexes: which order a
``customer_id`` belongs to, and which other orders share the same
``customer_unique_id`` (the real, repeat-customer identity).
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DEFAULT_CUSTOMERS_PATH = DATA_DIR / "olist_customers_dataset.csv"
DEFAULT_ORDERS_PATH = DATA_DIR / "olist_orders_dataset.csv"


class CustomerRepository:
    def __init__(
        self,
        customers_csv_path: str | Path = DEFAULT_CUSTOMERS_PATH,
        orders_csv_path: str | Path = DEFAULT_ORDERS_PATH,
    ) -> None:
        self.customers_csv_path = Path(customers_csv_path)
        self.orders_csv_path = Path(orders_csv_path)
        self._customers: dict[str, dict[str, Any]] | None = None
        # customer_unique_id -> [(order_purchase_timestamp, order_id), ...]
        self._orders_by_unique_id: dict[str, list[tuple[str, str]]] | None = None

    def _load(self) -> None:
        if self._customers is not None:
            return
        with self.customers_csv_path.open(encoding="utf-8", newline="") as source:
            self._customers = {
                row["customer_id"]: dict(row) for row in csv.DictReader(source)
            }

        orders_by_unique_id: dict[str, list[tuple[str, str]]] = defaultdict(list)
        with self.orders_csv_path.open(encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                customer = self._customers.get(row["customer_id"])
                if customer is None:
                    continue
                unique_id = customer["customer_unique_id"]
                orders_by_unique_id[unique_id].append(
                    (row.get("order_purchase_timestamp") or "", row["order_id"])
                )
        for entries in orders_by_unique_id.values():
            entries.sort(key=lambda entry: entry[0])
        self._orders_by_unique_id = dict(orders_by_unique_id)

    def get_customer(self, customer_id: str) -> dict[str, Any] | None:
        self._load()
        assert self._customers is not None
        customer = self._customers.get(customer_id)
        return dict(customer) if customer is not None else None

    def get_related_order_ids(self, customer_unique_id: str, exclude_order_id: str) -> list[str]:
        """All order IDs for the same real customer, oldest first, excluding the case order."""
        self._load()
        assert self._orders_by_unique_id is not None
        entries = self._orders_by_unique_id.get(customer_unique_id, [])
        ordered = [order_id for _, order_id in entries if order_id != exclude_order_id]
        return list(dict.fromkeys(ordered))
