"""Data layer: load Olist CSVs and expose lookup functions keyed by order_id.

All joins follow the keys documented in README.md section 2. This module
performs no business-rule computation - it only retrieves raw rows.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


@dataclass
class DataStore:
    orders: pd.DataFrame
    customers: pd.DataFrame
    order_items: pd.DataFrame
    order_payments: pd.DataFrame
    order_reviews: pd.DataFrame
    products: pd.DataFrame
    sellers: pd.DataFrame
    category_translation: pd.DataFrame
    geolocation: pd.DataFrame = field(repr=False)

    @classmethod
    def load(cls, data_dir: str = DATA_DIR) -> "DataStore":
        def read(name: str) -> pd.DataFrame:
            return pd.read_csv(os.path.join(data_dir, name))

        return cls(
            orders=read("olist_orders_dataset.csv"),
            customers=read("olist_customers_dataset.csv"),
            order_items=read("olist_order_items_dataset.csv"),
            order_payments=read("olist_order_payments_dataset.csv"),
            order_reviews=read("olist_order_reviews_dataset.csv"),
            products=read("olist_products_dataset.csv"),
            sellers=read("olist_sellers_dataset.csv"),
            category_translation=read("product_category_name_translation.csv"),
            geolocation=read("olist_geolocation_dataset.csv"),
        )

    # ---- single-order lookups -------------------------------------------------

    def get_order(self, order_id: str) -> dict | None:
        rows = self.orders[self.orders["order_id"] == order_id]
        if rows.empty:
            return None
        return rows.iloc[0].to_dict()

    def get_customer(self, customer_id: str) -> dict | None:
        rows = self.customers[self.customers["customer_id"] == customer_id]
        if rows.empty:
            return None
        return rows.iloc[0].to_dict()

    def get_items(self, order_id: str) -> list[dict]:
        rows = self.order_items[self.order_items["order_id"] == order_id]
        return rows.sort_values("order_item_id").to_dict("records")

    def get_payments(self, order_id: str) -> list[dict]:
        rows = self.order_payments[self.order_payments["order_id"] == order_id]
        return rows.sort_values("payment_sequential").to_dict("records")

    def get_sellers_by_ids(self, seller_ids: list[str]) -> list[dict]:
        rows = self.sellers[self.sellers["seller_id"].isin(seller_ids)]
        return rows.to_dict("records")

    def get_products_by_ids(self, product_ids: list[str]) -> list[dict]:
        rows = self.products[self.products["product_id"].isin(product_ids)]
        merged = rows.merge(
            self.category_translation, on="product_category_name", how="left"
        )
        return merged.to_dict("records")

    # ---- customer history -------------------------------------------------

    def get_customer_unique_id(self, customer_id: str) -> str | None:
        customer = self.get_customer(customer_id)
        return customer["customer_unique_id"] if customer else None

    def get_related_order_ids(self, customer_unique_id: str, exclude_order_id: str) -> list[str]:
        cust_ids = self.customers[
            self.customers["customer_unique_id"] == customer_unique_id
        ]["customer_id"]
        related_orders = self.orders[self.orders["customer_id"].isin(cust_ids)]
        related_orders = related_orders[related_orders["order_id"] != exclude_order_id]
        return related_orders["order_id"].tolist()
