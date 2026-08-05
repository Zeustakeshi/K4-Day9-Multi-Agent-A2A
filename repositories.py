import csv
from pathlib import Path

class CsvRepository:
    def __init__(self, path: Path, key: str | None = None):
        self.rows = []
        with path.open(encoding="utf-8-sig", newline="") as f: self.rows = list(csv.DictReader(f))
        self.by_id = {r[key]: r for r in self.rows} if key else {}
    def get(self, key): return self.by_id.get(key)

class Repositories:
    def __init__(self, data_dir: Path):
        self.orders = CsvRepository(data_dir / "olist_orders_dataset.csv", "order_id")
        self.customers = CsvRepository(data_dir / "olist_customers_dataset.csv", "customer_id")
        self.items = CsvRepository(data_dir / "olist_order_items_dataset.csv")
        self.products = CsvRepository(data_dir / "olist_products_dataset.csv", "product_id")
        self.sellers = CsvRepository(data_dir / "olist_sellers_dataset.csv", "seller_id")
        self.payments = CsvRepository(data_dir / "olist_order_payments_dataset.csv")
        self.translation = CsvRepository(data_dir / "product_category_name_translation.csv", "product_category_name")
