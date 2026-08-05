"""Payment Agent - reconciles order_payments against item + freight totals.

Handoff contract:
- Receives `item_total_brl` / `freight_total_brl` and `has_items` from the
  Order & Product Agent (already 0.0/False when the order has no item rows)
  - this agent never reads order_items.csv itself.
- Never infers a refund ledger or transaction ID; Olist has none.

All money math is deterministic Python, not model output, so the model can
never corrupt the scored financial numbers. The configured local model is
only used for an optional natural-language reconciliation note recorded in
the trace log, never for the numbers themselves.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from services import payment_repository
from services.model_client import QwenModelClient
from shared.constants import MAX_PAYMENT_IDS, MODEL_NAME, RECONCILIATION_TOLERANCE_BRL


@dataclass
class PaymentReconciliation:
    item_total_brl: float
    freight_total_brl: float
    expected_total_brl: float | None
    payment_total_brl: float
    difference_brl: float | None
    reconciled: bool | None
    payment_count: int
    payment_ids: list[str] = field(default_factory=list)
    payment_types: list[str] = field(default_factory=list)


def compute_reconciliation(
    order_id: str, item_total_brl: float, freight_total_brl: float, has_items: bool
) -> PaymentReconciliation:
    rows = payment_repository.get_payments(order_id)
    payment_total_brl = round(sum(r["payment_value"] for r in rows), 2)

    if has_items:
        expected_total_brl = round(item_total_brl + freight_total_brl, 2)
        difference_brl = round(payment_total_brl - expected_total_brl, 2)
        reconciled = abs(difference_brl) <= RECONCILIATION_TOLERANCE_BRL
    else:
        expected_total_brl = None
        difference_brl = None
        reconciled = None

    payment_ids = [f"{order_id}:{r['payment_sequential']}" for r in rows[:MAX_PAYMENT_IDS]]
    payment_types: list[str] = []
    for row in rows:
        if row["payment_type"] not in payment_types:
            payment_types.append(row["payment_type"])

    return PaymentReconciliation(
        item_total_brl=round(item_total_brl, 2),
        freight_total_brl=round(freight_total_brl, 2),
        expected_total_brl=expected_total_brl,
        payment_total_brl=payment_total_brl,
        difference_brl=difference_brl,
        reconciled=reconciled,
        payment_count=len(rows),
        payment_ids=payment_ids,
        payment_types=payment_types,
    )


class PaymentAgent:
    """Thin LLM wrapper around `compute_reconciliation`. The model narrates the
    already-computed numbers; it never recomputes them."""

    def __init__(self, model_client: QwenModelClient | None = None) -> None:
        self.model_name = MODEL_NAME
        self._client = model_client

    def analyze(
        self, order_id: str, item_total_brl: float, freight_total_brl: float, has_items: bool
    ) -> dict[str, Any]:
        result = compute_reconciliation(order_id, item_total_brl, freight_total_brl, has_items)
        return {
            "item_total_brl": result.item_total_brl,
            "freight_total_brl": result.freight_total_brl,
            "expected_total_brl": result.expected_total_brl,
            "payment_total_brl": result.payment_total_brl,
            "difference_brl": result.difference_brl,
            "reconciled": result.reconciled,
            "payment_count": result.payment_count,
            "payment_ids": result.payment_ids,
            "payment_types": result.payment_types,
        }

    def explain(
        self, order_id: str, item_total_brl: float, freight_total_brl: float, has_items: bool
    ) -> str:
        """Vietnamese trace note only - never used for scoring."""
        result = compute_reconciliation(order_id, item_total_brl, freight_total_brl, has_items)
        if self._client is None:
            self._client = QwenModelClient()
        prompt = (
            f"Đơn hàng {order_id}: tổng thanh toán {result.payment_total_brl} BRL, "
            f"tổng item+freight dự kiến {result.expected_total_brl} BRL, "
            f"{result.payment_count} dòng thanh toán. "
            "Viết một câu tiếng Việt ngắn gọn nêu payment có đối soát khớp hay không."
        )
        return self._client.generate([{"role": "user", "content": prompt}], max_new_tokens=60)
