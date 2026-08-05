"""Test nghiệp vụ Policy Agent — bắt lỗi thứ tự ưu tiên EC_POLICY_V2 (quan trọng nhất)."""

import pytest

from common.llm_client import call_agent
from tests.conftest import build_dossier, load_input_case


def test_EC_002_split_payment_does_not_override_late_delivery_seller(store, prompts):
    """Test quan trọng nhất: split_payment=true KHÔNG được lấn át late_delivery_seller.

    EC_002 có 2 dòng payment (thoả điều kiện valid_split_payment) NHƯNG seller giao
    trễ hạn thật (thoả điều kiện late_delivery_seller, đứng trước trong thứ tự ưu
    tiên) -> primary_issue PHẢI là late_delivery_seller.
    Chạy lặp lại 3 lần để xác nhận ổn định (LLM có thể dao động nhẹ).
    """
    dossier = build_dossier(store, prompts, "EC_002")
    assert dossier["payment"]["split_payment"] is True
    assert dossier["delivery"]["late_handoff_seller_ids"], "case cần seller trễ hạn để test có ý nghĩa"

    for _ in range(3):
        result, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")
        assert result["primary_issue"] == "late_delivery_seller", result
        assert "split_payment" in result["secondary_issues"]


def test_valid_split_payment_excludes_verify_payment_allocation(store, prompts):
    dossier = build_dossier(store, prompts, "EC_008")
    result, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")

    assert result["primary_issue"] == "valid_split_payment"
    assert "verify_payment_allocation" not in result["resolution_actions"]


def test_late_delivery_seller_action_order(store, prompts):
    dossier = build_dossier(store, prompts, "EC_006")
    result, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")

    assert result["primary_issue"] == "late_delivery_seller"
    assert result["resolution_actions"][0] == "refund_freight"
    assert result["resolution_actions"][1] == "review_seller_handoff"


@pytest.mark.parametrize(
    "case_id",
    [
        "EC_004",  # canceled_order_paid
        "EC_009",  # canceled_order_paid
        "EC_012",  # unavailable_order_paid
        "EC_031",  # unavailable_order_paid
        "EC_002",  # late_delivery_seller
        "EC_048",  # late_delivery_seller
        "EC_003",  # late_delivery_logistics
        "EC_017",  # late_delivery_logistics
        "EC_008",  # valid_split_payment
        "EC_049",  # valid_split_payment
        "EC_001",  # unsupported_late_claim
        "EC_050",  # unsupported_late_claim
    ],
)
def test_primary_issue_matches_expected_fixture(store, prompts, expected_primary_issues, case_id):
    dossier = build_dossier(store, prompts, case_id)
    result, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")

    expected = expected_primary_issues[case_id]
    assert result["primary_issue"] == expected, (
        f"{case_id}: expected {expected}, got {result['primary_issue']}. "
        f"Dossier: {dossier}"
    )
