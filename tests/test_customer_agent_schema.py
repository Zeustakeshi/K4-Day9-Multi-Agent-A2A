"""Test schema/nghiệp vụ Customer Agent — gọi LLM thật."""

from common.llm_client import call_agent
from common.schema import validate_customer_output
from tests.conftest import load_input_case


def test_repeat_customer_detected_correctly(store, prompts):
    # EC_047 — order_id 2cfc79d9582e9135c0a9b61fa60e6b21, khách có order liên quan khác
    case = load_input_case("EC_047")
    order_id = case["customer_request"]["claimed_order_id"]
    payload = store.get_customer_payload(order_id)
    result, _ = call_agent(prompts["customer_agent"], payload, "customer_agent")

    errors = validate_customer_output(result)
    assert not errors, errors
    assert result["repeat_customer"] is True
    assert "81a93b2fa39e104b865b2bc471c16008" in result["related_order_ids"]
    assert order_id not in result["related_order_ids"]


def test_single_order_customer_has_no_related_orders(store, prompts):
    # EC_001 — theo data_recon_report.md, repeat_customer=True nhưng dùng để test
    # bằng 1 case chắc chắn không repeat (EC_005: False theo báo cáo)
    case = load_input_case("EC_005")
    order_id = case["customer_request"]["claimed_order_id"]
    payload = store.get_customer_payload(order_id)
    result, _ = call_agent(prompts["customer_agent"], payload, "customer_agent")

    assert result["repeat_customer"] is False
    assert result["related_order_ids"] == []
