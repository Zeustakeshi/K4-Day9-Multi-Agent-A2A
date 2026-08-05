"""Coordinator - runs one case through all 6 agents and assembles the output
JSON per the schema in README.md section 6.
"""

from __future__ import annotations

from agents import customer_agent, delivery_agent, order_product_agent, payment_agent, policy_agent, verifier_agent
from evidence import build_evidence_ids


def run_case(data_store, case: dict, trace_logger=None) -> tuple[dict, bool, list[str]]:
    case_id = case["case_id"]
    order_id = case["customer_request"]["claimed_order_id"]
    order = data_store.get_order(order_id)

    if order is None:
        raise ValueError(f"{case_id}: claimed_order_id {order_id} not found in orders CSV")

    customer_result = customer_agent.run(data_store, case, trace_logger)
    order_product_result = order_product_agent.run(data_store, case, trace_logger)
    items = order_product_result["items"]
    payment_result = payment_agent.run(data_store, case, items, trace_logger)
    delivery_result = delivery_agent.run(order, items, case, trace_logger)

    policy_result = policy_agent.run(
        order=order,
        items=items,
        payments=payment_result["payments"],
        seller_ids=order_product_result["seller_ids"],
        category_names=order_product_result["category_names"],
        related_order_ids=customer_result["related_order_ids"],
        delivery=delivery_result,
        reconciliation=payment_result["reconciliation"],
        case=case,
        trace_logger=trace_logger,
    )

    responsible_seller_ids = [
        p["party_id"] for p in policy_result["responsible_parties"] if p["party_type"] == "seller"
    ]
    evidence_ids = build_evidence_ids(
        order_id, items, payment_result["payments"], responsible_seller_ids, policy_result["root_cause"]
    )

    item_ids = [f"{order_id}:{i['order_item_id']}" for i in items][:5]
    payment_ids = [f"{order_id}:{p['payment_sequential']}" for p in payment_result["payments"]][:5]

    output = {
        "case_id": case_id,
        "case_assessment": {
            "primary_issue": policy_result["primary_issue"],
            "secondary_issues": policy_result["secondary_issues"],
            "case_status": policy_result["case_status"],
            "confidence": policy_result["confidence"],
        },
        "affected_entities": {
            "order_ids": [order_id],
            "item_ids": item_ids,
            "seller_ids": order_product_result["seller_ids"][:3],
            "payment_ids": payment_ids,
        },
        "customer_context": {
            "customer_unique_id": customer_result["customer_unique_id"],
            "related_order_ids": customer_result["related_order_ids"],
        },
        "product_context": {
            "product_ids": order_product_result["product_ids"][:5],
            "category_names": order_product_result["category_names"][:5],
        },
        "delivery_analysis": {
            "delivered_at": delivery_result["delivered_at"],
            "estimated_delivery_at": delivery_result["estimated_delivery_at"],
            "carrier_handoff_at": delivery_result["carrier_handoff_at"],
            "delivery_variance_hours": delivery_result["delivery_variance_hours"],
            "seller_handoff_analysis": delivery_result["seller_handoff_analysis"],
            "late_handoff_seller_ids": delivery_result["late_handoff_seller_ids"],
        },
        "payment_reconciliation": payment_result["reconciliation"],
        "root_cause_analysis": {
            "ranked_causes": [{"cause_code": policy_result["root_cause"], "rank": 1}],
            "responsible_parties": policy_result["responsible_parties"][:3],
        },
        "evidence_ids": evidence_ids,
        "financial_resolution": {
            "currency": "BRL",
            "recommended_refund_brl": policy_result["refund_brl"],
        },
        "resolution_actions": policy_result["actions"],
    }

    is_valid, issues = verifier_agent.run(
        output, items, payment_result["payments"], order_product_result["seller_ids"], case, trace_logger
    )

    return output, is_valid, issues
