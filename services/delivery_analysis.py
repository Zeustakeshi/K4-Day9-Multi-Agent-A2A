"""Deterministic delivery-timeline comparisons for EC_POLICY_V2.

Timestamps are compared as parsed values straight from the CSV; the brief
says no timezone conversion is required.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

HOURS_PER_SECOND = 1 / 3600


def parse_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value)


def hours_between(later: datetime | None, earlier: datetime | None) -> float | None:
    """``later - earlier`` in hours, rounded to 2 decimals, or None if either is missing."""
    if later is None or earlier is None:
        return None
    return round((later - earlier).total_seconds() * HOURS_PER_SECOND, 2)


def delivered_late(order: dict[str, Any]) -> bool | None:
    """True when the customer delivery happened after the estimated date.

    Returns None when either timestamp is missing (undelivered orders), so the
    policy engine can distinguish "on time" from "cannot evaluate".
    """
    delivered = parse_timestamp(order.get("order_delivered_customer_date"))
    estimated = parse_timestamp(order.get("order_estimated_delivery_date"))
    if delivered is None or estimated is None:
        return None
    return delivered > estimated


def seller_handoff_analysis(order: dict[str, Any], items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Per-seller handoff variance: carrier pickup vs each seller's earliest shipping limit."""
    carrier_handoff = parse_timestamp(order.get("order_delivered_carrier_date"))

    limits_by_seller: dict[str, datetime] = {}
    order_by_seller: dict[str, str] = {}
    for item in items:
        seller_id = item["seller_id"]
        limit = parse_timestamp(item.get("shipping_limit_date"))
        if limit is None:
            continue
        if seller_id not in limits_by_seller or limit < limits_by_seller[seller_id]:
            limits_by_seller[seller_id] = limit
            order_by_seller[seller_id] = item.get("shipping_limit_date") or ""

    analysis: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in items:
        seller_id = item["seller_id"]
        if seller_id in seen or seller_id not in limits_by_seller:
            continue
        seen.add(seller_id)
        shipping_limit_at = order_by_seller[seller_id]
        variance = hours_between(carrier_handoff, limits_by_seller[seller_id])
        analysis.append(
            {
                "seller_id": seller_id,
                "shipping_limit_at": shipping_limit_at,
                "handoff_variance_hours": variance,
                "late_handoff": bool(variance is not None and variance > 0),
            }
        )
    return analysis
