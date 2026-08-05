"""Hạ tầng đọc CSV và cắt lọc dữ liệu thô theo order_id/customer_unique_id.

CHỈ làm nhiệm vụ đọc file + lọc đúng dòng liên quan, đóng gói thành dict/JSON.
KHÔNG được có bất kỳ dòng code nào gọi sum(), so sánh datetime, hay if/elif áp
luật nghiệp vụ — mọi tính toán/suy luận thuộc về agent (LLM).
"""

import os
import pandas as pd

DATA_DIR = os.environ.get("DATA_DIR", "./data")


def _rows(df: pd.DataFrame) -> list[dict]:
    """Convert a DataFrame to a list of plain dicts, NaN -> None, cho JSON-serializable."""
    return df.astype(object).where(pd.notnull(df), None).to_dict(orient="records")


class DataStore:
    """Đọc 1 lần toàn bộ 7 CSV Olist liên quan, giữ trong bộ nhớ để tra cứu."""

    def __init__(self, data_dir: str = DATA_DIR):
        self.orders = pd.read_csv(os.path.join(data_dir, "olist_orders_dataset.csv"))
        self.order_items = pd.read_csv(os.path.join(data_dir, "olist_order_items_dataset.csv"))
        self.order_payments = pd.read_csv(os.path.join(data_dir, "olist_order_payments_dataset.csv"))
        self.customers = pd.read_csv(os.path.join(data_dir, "olist_customers_dataset.csv"))
        self.sellers = pd.read_csv(os.path.join(data_dir, "olist_sellers_dataset.csv"))
        self.products = pd.read_csv(os.path.join(data_dir, "olist_products_dataset.csv"))
        self.category_translation = pd.read_csv(
            os.path.join(data_dir, "product_category_name_translation.csv")
        )

    # ------------------------------------------------------------------
    # PHA 1 — Order & Product Agent
    # ------------------------------------------------------------------
    def get_order_product_payload(self, order_id: str) -> dict:
        order_rows = self.orders[self.orders["order_id"] == order_id]
        order_row = _rows(order_rows)[0] if len(order_rows) else None

        items_rows = self.order_items[self.order_items["order_id"] == order_id]
        order_items_rows = _rows(items_rows)

        seller_ids = items_rows["seller_id"].unique().tolist() if len(items_rows) else []
        sellers_rows = _rows(self.sellers[self.sellers["seller_id"].isin(seller_ids)])

        product_ids = items_rows["product_id"].unique().tolist() if len(items_rows) else []
        products_df = self.products[self.products["product_id"].isin(product_ids)]
        products_rows = _rows(products_df)

        category_names = products_df["product_category_name"].dropna().unique().tolist()
        category_translation_rows = _rows(
            self.category_translation[
                self.category_translation["product_category_name"].isin(category_names)
            ]
        )

        return {
            "order_row": order_row,
            "order_items_rows": order_items_rows,
            "sellers_rows": sellers_rows,
            "products_rows": products_rows,
            "category_translation_rows": category_translation_rows,
        }

    # ------------------------------------------------------------------
    # PHA 2 — Customer Agent
    # ------------------------------------------------------------------
    def get_customer_payload(self, order_id: str) -> dict:
        order_rows = self.orders[self.orders["order_id"] == order_id]
        if len(order_rows) == 0:
            return {
                "current_order_id": order_id,
                "customer_row": None,
                "all_customer_rows_same_unique_id": [],
                "orders_rows_for_related_customers": [],
            }
        customer_id = order_rows.iloc[0]["customer_id"]

        customer_rows = self.customers[self.customers["customer_id"] == customer_id]
        customer_row = _rows(customer_rows)[0] if len(customer_rows) else None

        if customer_row is None:
            all_same_unique = []
        else:
            unique_id = customer_row["customer_unique_id"]
            all_same_unique = _rows(
                self.customers[self.customers["customer_unique_id"] == unique_id]
            )

        related_customer_ids = [r["customer_id"] for r in all_same_unique]
        orders_for_related = _rows(
            self.orders[self.orders["customer_id"].isin(related_customer_ids)]
        )

        return {
            "current_order_id": order_id,
            "customer_row": customer_row,
            "all_customer_rows_same_unique_id": all_same_unique,
            "orders_rows_for_related_customers": orders_for_related,
        }

    # ------------------------------------------------------------------
    # PHA 2 — Payment Agent
    # ------------------------------------------------------------------
    def get_payment_payload(self, order_id: str, items: list[dict]) -> dict:
        payment_rows = _rows(self.order_payments[self.order_payments["order_id"] == order_id])
        return {
            "order_payments_rows": payment_rows,
            "items": items,
        }
