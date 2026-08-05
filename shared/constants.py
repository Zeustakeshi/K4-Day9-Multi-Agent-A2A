from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
LOG_DIR = ROOT / "logging"

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
MODEL_PARAMETERS = "1.54B"
POLICY_VERSION = "EC_POLICY_V2"
TOLERANCE_BRL = 0.10

CSV_FILES = {
    "orders": DATA_DIR / "olist_orders_dataset.csv",
    "items": DATA_DIR / "olist_order_items_dataset.csv",
    "payments": DATA_DIR / "olist_order_payments_dataset.csv",
    "sellers": DATA_DIR / "olist_sellers_dataset.csv",
    "customers": DATA_DIR / "olist_customers_dataset.csv",
    "products": DATA_DIR / "olist_products_dataset.csv",
    "reviews": DATA_DIR / "olist_order_reviews_dataset.csv",
    "categories": DATA_DIR / "product_category_name_translation.csv",
}
