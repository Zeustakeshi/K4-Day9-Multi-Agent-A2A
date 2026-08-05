from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
TRACE_PATH = ROOT / "trace.jsonl"
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
POLICY_VERSION = "EC_POLICY_V2"
MAX = {"order_ids": 5, "item_ids": 5, "seller_ids": 3, "payment_ids": 5,
       "related_order_ids": 5, "product_ids": 5, "category_names": 5,
       "ranked_causes": 3, "responsible_parties": 3, "evidence_ids": 20,
       "resolution_actions": 5}
ROOT_CAUSES = {
    "canceled_order_paid": "ORDER_CANCELED_AFTER_PAYMENT",
    "unavailable_order_paid": "ORDER_UNAVAILABLE_AFTER_PAYMENT",
    "late_delivery_seller": "SELLER_HANDOFF_AFTER_LIMIT",
    "late_delivery_logistics": "CARRIER_DELIVERED_AFTER_ESTIMATE",
    "valid_split_payment": "MULTIPLE_PAYMENTS_RECONCILED",
    "unsupported_late_claim": "DELIVERY_WITHIN_ESTIMATE",
}
