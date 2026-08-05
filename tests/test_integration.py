"""End-to-end coordinator tests over real input cases (LLM disabled).

Expected values were derived directly from the raw CSVs (data/olist_*.csv)
independently of the pipeline code, one case per policy rule / secondary
issue combination actually present in EC_001-EC_005.
"""
import json
from pathlib import Path

import pytest

from agents.coordinator_agent import CoordinatorAgent
from shared.schemas import validate_case_output

ROOT = Path(__file__).resolve().parents[1]

# case_id -> (primary_issue, secondary_issues, refund, payment_total, actions)
EXPECTED = {
    "EC_001": (
        "unsupported_late_claim",
        ["multi_item_order", "repeat_customer"],
        0.0,
        237.34,
        ["reject_late_refund"],
    ),
    "EC_002": (
        "late_delivery_seller",
        ["split_payment", "repeat_customer"],
        18.27,
        212.27,
        ["refund_freight", "review_seller_handoff", "verify_refund_completion", "verify_payment_allocation"],
    ),
    "EC_003": (
        "late_delivery_logistics",
        ["multi_item_order", "repeat_customer"],
        32.22,
        132.02,
        ["refund_freight", "review_carrier_delay", "verify_refund_completion"],
    ),
    "EC_004": (
        "canceled_order_paid",
        ["multi_item_order"],
        290.16,
        290.16,
        ["issue_full_refund", "verify_refund_completion"],
    ),
    "EC_005": (
        "late_delivery_logistics",
        ["multi_item_order", "multi_seller_order"],
        32.75,
        465.0,
        ["refund_freight", "review_carrier_delay", "verify_refund_completion", "coordinate_multi_seller_case"],
    ),
}


@pytest.fixture(scope="module")
def coordinator() -> CoordinatorAgent:
    return CoordinatorAgent(use_llm=False)


def _load_case(case_id: str) -> dict:
    return json.loads((ROOT / "input" / f"{case_id}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case_id", sorted(EXPECTED))
def test_case_end_to_end(coordinator: CoordinatorAgent, case_id: str) -> None:
    issue, secondary, refund, payment_total, actions = EXPECTED[case_id]
    output = coordinator.handle_case(_load_case(case_id))

    assert output["case_id"] == case_id
    assert output["case_assessment"]["primary_issue"] == issue
    assert output["case_assessment"]["secondary_issues"] == secondary
    assert output["financial_resolution"]["recommended_refund_brl"] == refund
    assert output["payment_reconciliation"]["payment_total_brl"] == payment_total
    assert output["resolution_actions"] == actions
    expected_status = "action_required" if refund > 0 else "no_action"
    assert output["case_assessment"]["case_status"] == expected_status
    assert validate_case_output(output) == []
    assert any(e.startswith("policy:") for e in output["evidence_ids"])
    assert output["affected_entities"]["order_ids"] == [
        _load_case(case_id)["customer_request"]["claimed_order_id"]
    ]


def test_repeat_customer_has_related_order_id(coordinator: CoordinatorAgent) -> None:
    output = coordinator.handle_case(_load_case("EC_001"))
    assert output["customer_context"]["related_order_ids"] == ["65bbd0719855fe808bb19f62dfa9f42c"]


def test_multi_seller_case_names_all_sellers_in_product_context(coordinator: CoordinatorAgent) -> None:
    output = coordinator.handle_case(_load_case("EC_005"))
    assert len(output["affected_entities"]["seller_ids"]) == 2


def test_canceled_case_has_no_seller_evidence(coordinator: CoordinatorAgent) -> None:
    output = coordinator.handle_case(_load_case("EC_004"))
    assert not any(e.startswith("seller:") for e in output["evidence_ids"])
    assert output["root_cause_analysis"]["responsible_parties"] == [
        {"party_type": "platform", "party_id": "OLIST_PLATFORM"}
    ]
