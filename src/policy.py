"""Deterministic policy engine implementing EC_POLICY_V2 (README.md section 4).

Rule priority, secondary-issue order, root-cause codes and action ordering are
hardcoded here as *policy* (per the spec), never as per-case shortcuts - the
same functions run for all 50 cases using only the evidence computed by
data_layer/calculations.
"""

from __future__ import annotations


def determine_primary_issue(
    order: dict,
    items: list[dict],
    payments: list[dict],
    delivery: dict,
    reconciliation: dict,
) -> dict:
    """Returns dict with primary_issue, responsible_parties, refund, root_cause, action."""

    order_status = order.get("order_status")
    payment_total = sum(p["payment_value"] for p in payments) if payments else 0.0

    if order_status == "canceled" and payment_total > 0:
        return {
            "primary_issue": "canceled_order_paid",
            "responsible_parties": [{"party_type": "platform", "party_id": "OLIST_PLATFORM"}],
            "refund_brl": round(payment_total, 2),
            "root_cause": "ORDER_CANCELED_AFTER_PAYMENT",
            "action": "issue_full_refund",
            "case_status": "action_required",
        }

    if order_status == "unavailable" and payment_total > 0:
        return {
            "primary_issue": "unavailable_order_paid",
            "responsible_parties": [{"party_type": "platform", "party_id": "OLIST_PLATFORM"}],
            "refund_brl": round(payment_total, 2),
            "root_cause": "ORDER_UNAVAILABLE_AFTER_PAYMENT",
            "action": "issue_full_refund",
            "case_status": "action_required",
        }

    is_late_delivery = bool(delivery.get("is_late_delivery"))
    late_seller_ids = delivery.get("late_handoff_seller_ids") or []
    freight_total = reconciliation.get("freight_total_brl") or 0.0

    if is_late_delivery and late_seller_ids:
        return {
            "primary_issue": "late_delivery_seller",
            "responsible_parties": [
                {"party_type": "seller", "party_id": sid} for sid in late_seller_ids
            ],
            "refund_brl": round(freight_total, 2),
            "root_cause": "SELLER_HANDOFF_AFTER_LIMIT",
            "action": "refund_freight",
            "case_status": "action_required",
        }

    if is_late_delivery and not late_seller_ids:
        return {
            "primary_issue": "late_delivery_logistics",
            "responsible_parties": [{"party_type": "logistics_provider", "party_id": "LOGISTICS_PROVIDER"}],
            "refund_brl": round(freight_total, 2),
            "root_cause": "CARRIER_DELIVERED_AFTER_ESTIMATE",
            "action": "refund_freight",
            "case_status": "action_required",
        }

    reconciled = reconciliation.get("reconciled")

    if len(payments) >= 2 and reconciled:
        return {
            "primary_issue": "valid_split_payment",
            "responsible_parties": [],
            "refund_brl": 0.0,
            "root_cause": "MULTIPLE_PAYMENTS_RECONCILED",
            "action": "explain_valid_split_payment",
            "case_status": "no_action",
        }

    if not is_late_delivery and reconciled:
        return {
            "primary_issue": "unsupported_late_claim",
            "responsible_parties": [],
            "refund_brl": 0.0,
            "root_cause": "DELIVERY_WITHIN_ESTIMATE",
            "action": "reject_late_refund",
            "case_status": "no_action",
        }

    # Fallback for cases that don't cleanly match a rule (e.g. missing dates,
    # unreconciled payment with no late delivery). Treated conservatively as
    # a claim that cannot be substantiated with verifiable evidence.
    return {
        "primary_issue": "unsupported_late_claim",
        "responsible_parties": [],
        "refund_brl": 0.0,
        "root_cause": "DELIVERY_WITHIN_ESTIMATE",
        "action": "reject_late_refund",
        "case_status": "no_action",
    }


def determine_secondary_issues(
    items: list[dict],
    payments: list[dict],
    seller_ids: list[str],
    category_names: list[str],
    related_order_ids: list[str],
) -> list[str]:
    issues = []
    if len(items) >= 2:
        issues.append("multi_item_order")
    if len(set(seller_ids)) >= 2:
        issues.append("multi_seller_order")
    if len(payments) >= 2:
        issues.append("split_payment")
    if related_order_ids:
        issues.append("repeat_customer")
    if len(set(category_names)) >= 2:
        issues.append("multiple_categories")
    return issues


def build_actions(primary_result: dict, secondary_issues: list[str]) -> list[str]:
    actions = [primary_result["action"]]

    if primary_result["primary_issue"] == "late_delivery_seller":
        actions.append("review_seller_handoff")
    elif primary_result["primary_issue"] == "late_delivery_logistics":
        actions.append("review_carrier_delay")

    if primary_result["case_status"] == "action_required":
        actions.append("verify_refund_completion")

    if "multi_seller_order" in secondary_issues:
        actions.append("coordinate_multi_seller_case")

    if "split_payment" in secondary_issues and primary_result["primary_issue"] != "valid_split_payment":
        actions.append("verify_payment_allocation")

    return actions[:5]


def compute_confidence(order: dict, items: list[dict], payments: list[dict], delivery: dict) -> float:
    """Deterministic confidence score based on completeness of verifiable evidence."""
    score = 0.95
    if not items:
        score -= 0.2
    if not payments:
        score -= 0.2
    if delivery.get("delivered_at") is None:
        score -= 0.1
    if delivery.get("estimated_delivery_at") is None:
        score -= 0.1
    if delivery.get("carrier_handoff_at") is None:
        score -= 0.1
    return round(max(0.5, min(0.99, score)), 2)
