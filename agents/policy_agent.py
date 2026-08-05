"""Policy Agent - applies EC_POLICY_V2 to the facts handed off by the
customer, order/product, payment and delivery agents."""
from __future__ import annotations

from typing import Any

from services.policy_engine import CaseFacts, PolicyDecision, decide


class PolicyAgent:
    def decide(
        self,
        order_product: dict[str, Any],
        payment: dict[str, Any],
        delivery: dict[str, Any],
        customer: dict[str, Any],
    ) -> PolicyDecision:
        facts = CaseFacts(
            order_found=order_product["order_found"],
            order_status=order_product["order_status"],
            item_total_brl=order_product["item_total_brl"],
            freight_total_brl=order_product["freight_total_brl"],
            payment_total_brl=payment["payment_total_brl"],
            payment_count=payment["payment_count"],
            reconciled=payment["reconciled"],
            delivered_late=delivery["delivered_late"],
            late_seller_ids=delivery["late_handoff_seller_ids"],
            seller_ids=order_product["all_seller_ids"],
            item_count=order_product["item_count"],
            category_count=order_product["category_count"],
            has_repeat_customer=customer["has_repeat_customer"],
        )
        return decide(facts)
