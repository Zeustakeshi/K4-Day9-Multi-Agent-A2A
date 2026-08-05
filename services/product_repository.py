"""Read-only access to the Olist products dataset."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DEFAULT_PRODUCTS_PATH = DATA_DIR / "olist_products_dataset.csv"


class ProductRepository:
    def __init__(self, products_csv_path: str | Path = DEFAULT_PRODUCTS_PATH) -> None:
        self.products_csv_path = Path(products_csv_path)
        self._products: dict[str, dict[str, Any]] | None = None

    def _load(self) -> None:
        if self._products is not None:
            return
        with self.products_csv_path.open(encoding="utf-8", newline="") as source:
            self._products = {
                row["product_id"]: dict(row) for row in csv.DictReader(source)
            }

    def get_product(self, product_id: str) -> dict[str, Any] | None:
        self._load()
        assert self._products is not None
        product = self._products.get(product_id)
        return dict(product) if product is not None else None

    def get_category_name(self, product_id: str) -> str | None:
        product = self.get_product(product_id)
        if product is None:
            return None
        category = product.get("product_category_name")
        return category or None
