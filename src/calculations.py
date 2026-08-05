"""Deterministic calculation engine.

Implements the exact formulas from README.md section 4. No LLM involved -
these numbers must be reproducible and auditable.
"""

from __future__ import annotations

from datetime import datetime

TS_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_ts(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, float) and value != value:  # NaN
        return None
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return None
    return datetime.strptime(text, TS_FORMAT)


def hours_between(later, earlier) -> float | None:
    if later is None or earlier is None:
        return None
    delta = later - earlier
    return round(delta.total_seconds() / 3600, 2)


def compute_delivery_analysis(order: dict, items: list[dict]) -> dict:
    delivered_at = parse_ts(order.get("order_delivered_customer_date"))
    estimated_at = parse_ts(order.get("order_estimated_delivery_date"))
    carrier_handoff_at = parse_ts(order.get("order_delivered_carrier_date"))

    delivery_variance_hours = hours_between(delivered_at, estimated_at)

    seller_handoff_analysis = []
    late_handoff_seller_ids: list[str] = []

    if items:
        limits_by_seller: dict[str, datetime] = {}
        for item in items:
            seller_id = item["seller_id"]
            limit = parse_ts(item.get("shipping_limit_date"))
            if limit is None:
                continue
            if seller_id not in limits_by_seller or limit < limits_by_seller[seller_id]:
                limits_by_seller[seller_id] = limit

        for seller_id, shipping_limit_at in limits_by_seller.items():
            handoff_variance_hours = hours_between(carrier_handoff_at, shipping_limit_at)
            late_handoff = bool(handoff_variance_hours is not None and handoff_variance_hours > 0)
            seller_handoff_analysis.append(
                {
                    "seller_id": seller_id,
                    "shipping_limit_at": shipping_limit_at.strftime(TS_FORMAT),
                    "handoff_variance_hours": handoff_variance_hours,
                    "late_handoff": late_handoff,
                }
            )
            if late_handoff:
                late_handoff_seller_ids.append(seller_id)

    return {
        "delivered_at": delivered_at.strftime(TS_FORMAT) if delivered_at else None,
        "estimated_delivery_at": estimated_at.strftime(TS_FORMAT) if estimated_at else None,
        "carrier_handoff_at": carrier_handoff_at.strftime(TS_FORMAT) if carrier_handoff_at else None,
        "delivery_variance_hours": delivery_variance_hours,
        "seller_handoff_analysis": seller_handoff_analysis,
        "late_handoff_seller_ids": late_handoff_seller_ids,
        "is_late_delivery": bool(delivery_variance_hours is not None and delivery_variance_hours > 0),
    }


def compute_payment_reconciliation(items: list[dict], payments: list[dict]) -> dict:
    payment_types = list(dict.fromkeys(p["payment_type"] for p in payments))

    if not items:
        return {
            "currency": "BRL",
            "item_total_brl": 0.0,
            "freight_total_brl": 0.0,
            "expected_total_brl": None,
            "payment_total_brl": round(sum(p["payment_value"] for p in payments), 2) if payments else 0.0,
            "difference_brl": None,
            "reconciled": None,
            "payment_types": payment_types,
        }

    item_total = round(sum(i["price"] for i in items), 2)
    freight_total = round(sum(i["freight_value"] for i in items), 2)
    expected_total = round(item_total + freight_total, 2)
    payment_total = round(sum(p["payment_value"] for p in payments), 2)
    difference = round(payment_total - expected_total, 2)
    reconciled = abs(difference) <= 0.10

    return {
        "currency": "BRL",
        "item_total_brl": item_total,
        "freight_total_brl": freight_total,
        "expected_total_brl": expected_total,
        "payment_total_brl": payment_total,
        "difference_brl": difference,
        "reconciled": reconciled,
        "payment_types": payment_types,
    }
