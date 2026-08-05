"""Structural validation for the EC_POLICY_V2 case output schema."""
from __future__ import annotations

from typing import Any

from shared.constants import (
    MAX_CATEGORY_NAMES,
    MAX_EVIDENCE_IDS,
    MAX_ITEM_IDS,
    MAX_ORDER_IDS,
    MAX_PAYMENT_IDS,
    MAX_PRODUCT_IDS,
    MAX_RANKED_CAUSES,
    MAX_RELATED_ORDER_IDS,
    MAX_RESOLUTION_ACTIONS,
    MAX_RESPONSIBLE_PARTIES,
    MAX_SELLER_IDS,
)

PRIMARY_ISSUES = frozenset(
    {
        "canceled_order_paid",
        "unavailable_order_paid",
        "late_delivery_seller",
        "late_delivery_logistics",
        "valid_split_payment",
        "unsupported_late_claim",
    }
)
SECONDARY_ISSUES = (
    "multi_item_order",
    "multi_seller_order",
    "split_payment",
    "repeat_customer",
    "multiple_categories",
)
SECONDARY_ISSUE_SET = frozenset(SECONDARY_ISSUES)
CASE_STATUSES = frozenset({"action_required", "no_action"})
RESOLUTION_ACTIONS = frozenset(
    {
        "issue_full_refund",
        "refund_freight",
        "explain_valid_split_payment",
        "reject_late_refund",
        "review_seller_handoff",
        "review_carrier_delay",
        "verify_refund_completion",
        "coordinate_multi_seller_case",
        "verify_payment_allocation",
    }
)
ENTITY_CAPS = {
    "order_ids": MAX_ORDER_IDS,
    "item_ids": MAX_ITEM_IDS,
    "seller_ids": MAX_SELLER_IDS,
    "payment_ids": MAX_PAYMENT_IDS,
}


def _is_money(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_case_output(output: dict[str, Any]) -> list[str]:
    """Return a list of structural violations (empty when the output is valid)."""
    violations: list[str] = []

    def _check(condition: bool, message: str) -> None:
        if not condition:
            violations.append(message)

    _check(isinstance(output.get("case_id"), str) and bool(output.get("case_id")), "case_id missing")

    assessment = output.get("case_assessment", {})
    _check(assessment.get("primary_issue") in PRIMARY_ISSUES, "invalid primary_issue")
    secondary = assessment.get("secondary_issues", [])
    _check(isinstance(secondary, list), "secondary_issues must be a list")
    if isinstance(secondary, list):
        _check(all(issue in SECONDARY_ISSUE_SET for issue in secondary), "unknown secondary issue")
        ordered = [issue for issue in SECONDARY_ISSUES if issue in secondary]
        _check(secondary == ordered, "secondary_issues out of business order")
    _check(assessment.get("case_status") in CASE_STATUSES, "invalid case_status")
    confidence = assessment.get("confidence")
    _check(
        isinstance(confidence, (int, float)) and 0.0 <= confidence <= 1.0,
        "confidence outside [0, 1]",
    )

    entities = output.get("affected_entities", {})
    for key, cap in ENTITY_CAPS.items():
        ids = entities.get(key)
        _check(isinstance(ids, list), f"{key} must be a list")
        if isinstance(ids, list):
            _check(len(ids) <= cap, f"{key} exceeds {cap} IDs")

    customer_context = output.get("customer_context", {})
    _check(isinstance(customer_context.get("customer_unique_id"), (str, type(None))), "customer_unique_id invalid")
    related = customer_context.get("related_order_ids", [])
    _check(isinstance(related, list) and len(related) <= MAX_RELATED_ORDER_IDS, "related_order_ids invalid")

    product_context = output.get("product_context", {})
    product_ids = product_context.get("product_ids", [])
    _check(isinstance(product_ids, list) and len(product_ids) <= MAX_PRODUCT_IDS, "product_ids invalid")
    categories = product_context.get("category_names", [])
    _check(isinstance(categories, list) and len(categories) <= MAX_CATEGORY_NAMES, "category_names invalid")

    delivery = output.get("delivery_analysis", {})
    _check("delivery_variance_hours" in delivery, "delivery_variance_hours missing")
    seller_handoffs = delivery.get("seller_handoff_analysis", [])
    _check(isinstance(seller_handoffs, list), "seller_handoff_analysis must be a list")

    payment = output.get("payment_reconciliation", {})
    _check(payment.get("currency") == "BRL", "payment_reconciliation currency must be BRL")
    for key in ("item_total_brl", "freight_total_brl", "payment_total_brl"):
        value = payment.get(key)
        _check(_is_money(value), f"payment_reconciliation.{key} missing")
        if _is_money(value):
            _check(round(value, 2) == value, f"payment_reconciliation.{key} not rounded to 2 decimals")
    for key in ("expected_total_brl", "difference_brl"):
        value = payment.get(key)
        _check(value is None or _is_money(value), f"payment_reconciliation.{key} must be number or null")
        if _is_money(value):
            _check(round(value, 2) == value, f"payment_reconciliation.{key} not rounded to 2 decimals")
    reconciled = payment.get("reconciled")
    _check(reconciled is None or isinstance(reconciled, bool), "payment_reconciliation.reconciled invalid")

    rca = output.get("root_cause_analysis", {})
    causes = rca.get("ranked_causes", [])
    _check(isinstance(causes, list) and 1 <= len(causes) <= MAX_RANKED_CAUSES, "ranked_causes count invalid")
    parties = rca.get("responsible_parties", [])
    _check(isinstance(parties, list) and len(parties) <= MAX_RESPONSIBLE_PARTIES, "responsible_parties count invalid")

    evidence = output.get("evidence_ids", [])
    _check(isinstance(evidence, list) and 1 <= len(evidence) <= MAX_EVIDENCE_IDS, "evidence_ids count invalid")

    financial = output.get("financial_resolution", {})
    _check(financial.get("currency") == "BRL", "financial_resolution currency must be BRL")
    refund = financial.get("recommended_refund_brl")
    _check(_is_money(refund), "recommended_refund_brl missing")
    if _is_money(refund):
        _check(round(refund, 2) == refund, "recommended_refund_brl not rounded to 2 decimals")
        _check(refund >= 0, "recommended_refund_brl negative")

    actions = output.get("resolution_actions", [])
    _check(
        isinstance(actions, list) and 1 <= len(actions) <= MAX_RESOLUTION_ACTIONS,
        "resolution_actions count invalid",
    )
    if isinstance(actions, list):
        for action in actions:
            _check(action in RESOLUTION_ACTIONS, f"unknown action {action!r}")

    return violations
