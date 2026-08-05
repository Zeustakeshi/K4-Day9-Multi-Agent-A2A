import re
from pathlib import Path
from typing import Iterable

PATTERNS = [re.compile(r"^order:[^:]+$"), re.compile(r"^item:[^:]+:[^:]+$"),
            re.compile(r"^payment:[^:]+:[^:]+$"), re.compile(r"^seller:[^:]+$"),
            re.compile(r"^policy:[A-Z0-9_]+$")]

def valid_format(value: str) -> bool:
    return any(p.match(value) for p in PATTERNS)

def evidence_exists(value: str, repos: dict) -> bool:
    if not valid_format(value): return False
    kind, *parts = value.split(":")
    if kind == "order": return parts[0] in repos["orders"].by_id
    if kind == "item": return any(r.get("order_id") == parts[0] and r.get("order_item_id") == parts[1] for r in repos["items"].rows)
    if kind == "payment": return any(r.get("order_id") == parts[0] and r.get("payment_sequential") == parts[1] for r in repos["payments"].rows)
    if kind == "seller": return parts[0] in repos["sellers"].by_id
    return parts[0] in {"SELLER_HANDOFF_AFTER_LIMIT", "CARRIER_DELIVERED_AFTER_ESTIMATE", "ORDER_CANCELED_AFTER_PAYMENT", "ORDER_UNAVAILABLE_AFTER_PAYMENT", "MULTIPLE_PAYMENTS_RECONCILED", "DELIVERY_WITHIN_ESTIMATE"}

def build_evidence(order_id: str, item_ids: Iterable[str], payment_ids: Iterable[str], seller_ids: Iterable[str], cause: str) -> list[str]:
    out = [f"order:{order_id}"]
    out += [f"item:{x}" for x in item_ids]
    out += [f"payment:{x}" for x in payment_ids]
    out += [f"seller:{x}" for x in seller_ids]
    out += [f"policy:{cause}"]
    return out
