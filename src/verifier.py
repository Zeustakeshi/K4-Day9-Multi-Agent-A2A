"""Deterministic schema/limit/evidence validation (README.md sections 5-6)."""

from __future__ import annotations

LIMITS = {
    "order_ids": 5,
    "item_ids": 5,
    "seller_ids": 3,
    "payment_ids": 5,
    "related_order_ids": 5,
    "product_ids": 5,
    "category_names": 5,
    "ranked_causes": 3,
    "responsible_parties": 3,
    "evidence_ids": 20,
    "resolution_actions": 5,
}


def validate(output: dict, valid_item_keys: set[str], valid_payment_keys: set[str], valid_seller_ids: set[str]) -> list[str]:
    issues: list[str] = []

    confidence = output["case_assessment"]["confidence"]
    if not (0 <= confidence <= 1):
        issues.append(f"confidence out of range: {confidence}")

    ae = output["affected_entities"]
    if len(ae["order_ids"]) > LIMITS["order_ids"]:
        issues.append("order_ids exceeds limit")
    if len(ae["item_ids"]) > LIMITS["item_ids"]:
        issues.append("item_ids exceeds limit")
    if len(ae["seller_ids"]) > LIMITS["seller_ids"]:
        issues.append("seller_ids exceeds limit")
    if len(ae["payment_ids"]) > LIMITS["payment_ids"]:
        issues.append("payment_ids exceeds limit")

    if len(output["customer_context"]["related_order_ids"]) > LIMITS["related_order_ids"]:
        issues.append("related_order_ids exceeds limit")

    pc = output["product_context"]
    if len(pc["product_ids"]) > LIMITS["product_ids"]:
        issues.append("product_ids exceeds limit")
    if len(pc["category_names"]) > LIMITS["category_names"]:
        issues.append("category_names exceeds limit")

    rca = output["root_cause_analysis"]
    if len(rca["ranked_causes"]) > LIMITS["ranked_causes"]:
        issues.append("ranked_causes exceeds limit")
    if len(rca["responsible_parties"]) > LIMITS["responsible_parties"]:
        issues.append("responsible_parties exceeds limit")

    if len(output["evidence_ids"]) > LIMITS["evidence_ids"]:
        issues.append("evidence_ids exceeds limit")
    if len(output["resolution_actions"]) > LIMITS["resolution_actions"]:
        issues.append("resolution_actions exceeds limit")

    for evidence_id in output["evidence_ids"]:
        kind = evidence_id.split(":", 1)[0]
        if kind == "item" and evidence_id not in valid_item_keys:
            issues.append(f"invalid evidence id: {evidence_id}")
        elif kind == "payment" and evidence_id not in valid_payment_keys:
            issues.append(f"invalid evidence id: {evidence_id}")
        elif kind == "seller" and evidence_id.split(":", 1)[1] not in valid_seller_ids:
            issues.append(f"invalid evidence id: {evidence_id}")

    if output["case_assessment"]["case_status"] not in ("action_required", "no_action"):
        issues.append("invalid case_status")

    return issues
