"""Tests for output verification (schema, evidence existence, finance gates).

Uses the real EC_004 case (canceled order, single payment, 2 items) so
evidence existence checks run against the actual CSVs.
"""
import copy

from agents.verifier_agent import VerifierAgent

ORDER_ID = "5d9c5817e278892b7498d90bfa28ade8"  # EC_004, canceled, 1 payment, 2 items
VALID_OUTPUT = {
    "case_id": "EC_004",
    "case_assessment": {
        "primary_issue": "canceled_order_paid",
        "secondary_issues": ["multi_item_order"],
        "case_status": "action_required",
        "confidence": 0.95,
    },
    "affected_entities": {
        "order_ids": [ORDER_ID],
        "item_ids": [f"{ORDER_ID}:1", f"{ORDER_ID}:2"],
        "seller_ids": ["340636a908b13bbe0f4fb63fbe1d0c03"],
        "payment_ids": [f"{ORDER_ID}:1"],
    },
    "customer_context": {
        "customer_unique_id": "67a7e94ec59ef6d6ba83942c81d39b9a",
        "related_order_ids": [],
    },
    "product_context": {
        "product_ids": ["f6dc856631040b5a7843b14a94b09b96"],
        "category_names": ["pet_shop"],
    },
    "delivery_analysis": {
        "delivered_at": None,
        "estimated_delivery_at": "2018-05-10 00:00:00",
        "carrier_handoff_at": None,
        "delivery_variance_hours": None,
        "seller_handoff_analysis": [
            {
                "seller_id": "340636a908b13bbe0f4fb63fbe1d0c03",
                "shipping_limit_at": "2018-05-03 08:31:17",
                "handoff_variance_hours": None,
                "late_handoff": False,
            }
        ],
        "late_handoff_seller_ids": [],
    },
    "payment_reconciliation": {
        "currency": "BRL",
        "item_total_brl": 221.8,
        "freight_total_brl": 68.36,
        "expected_total_brl": 290.16,
        "payment_total_brl": 290.16,
        "difference_brl": 0.0,
        "reconciled": True,
        "payment_types": ["credit_card"],
    },
    "root_cause_analysis": {
        "ranked_causes": [{"cause_code": "ORDER_CANCELED_AFTER_PAYMENT", "rank": 1}],
        "responsible_parties": [{"party_type": "platform", "party_id": "OLIST_PLATFORM"}],
    },
    "evidence_ids": [
        f"order:{ORDER_ID}",
        f"item:{ORDER_ID}:1",
        f"item:{ORDER_ID}:2",
        f"payment:{ORDER_ID}:1",
        "policy:ORDER_CANCELED_AFTER_PAYMENT",
    ],
    "financial_resolution": {
        "currency": "BRL",
        "recommended_refund_brl": 290.16,
    },
    "resolution_actions": ["issue_full_refund", "verify_refund_completion"],
}


def test_valid_output_passes() -> None:
    assert VerifierAgent().verify(copy.deepcopy(VALID_OUTPUT)) == []


def test_nonexistent_evidence_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["evidence_ids"].append("payment:" + "0" * 32 + ":1")
    violations = VerifierAgent().verify(output)
    assert any("not found in data" in v for v in violations)


def test_malformed_evidence_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["evidence_ids"].append("transaction:abc123")
    violations = VerifierAgent().verify(output)
    assert any("malformed" in v for v in violations)


def test_refund_mismatching_policy_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["financial_resolution"]["recommended_refund_brl"] = 9.34
    violations = VerifierAgent().verify(output)
    assert any("does not match policy" in v for v in violations)


def test_case_status_inconsistent_with_refund_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["case_assessment"]["case_status"] = "no_action"
    violations = VerifierAgent().verify(output)
    assert any("inconsistent with refund" in v for v in violations)


def test_entity_cap_violation_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["affected_entities"]["item_ids"] = [f"{ORDER_ID}:{n}" for n in range(1, 8)]
    violations = VerifierAgent().verify(output)
    assert any("exceeds 5" in v for v in violations)


def test_confidence_out_of_range_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["case_assessment"]["confidence"] = 1.2
    violations = VerifierAgent().verify(output)
    assert any("confidence" in v for v in violations)


def test_secondary_issues_out_of_order_is_flagged() -> None:
    output = copy.deepcopy(VALID_OUTPUT)
    output["case_assessment"]["secondary_issues"] = ["repeat_customer", "multi_item_order"]
    violations = VerifierAgent().verify(output)
    assert any("business order" in v for v in violations)
