"""Evidence ID builder - only emits IDs that are directly constructible from
the CSV rows actually retrieved (README.md section 5)."""

from __future__ import annotations


def build_evidence_ids(
    order_id: str,
    items: list[dict],
    payments: list[dict],
    responsible_seller_ids: list[str],
    root_cause: str,
) -> list[str]:
    evidence = [f"order:{order_id}"]

    for item in items:
        evidence.append(f"item:{order_id}:{item['order_item_id']}")

    for payment in payments:
        evidence.append(f"payment:{order_id}:{payment['payment_sequential']}")

    for seller_id in responsible_seller_ids:
        evidence.append(f"seller:{seller_id}")

    evidence.append(f"policy:{root_cause}")

    return evidence[:20]
