"""Test schema/nghiệp vụ Payment Agent — gọi LLM thật (chuỗi Order&Product -> Payment)."""

from common.llm_client import call_agent
from common.schema import validate_payment_output
from tests.conftest import load_input_case


def test_reconciled_payment_matches_expected_total(store, prompts):
    case = load_input_case("EC_001")
    order_id = case["customer_request"]["claimed_order_id"]
    op_payload = store.get_order_product_payload(order_id)
    op_result, _ = call_agent(prompts["order_product_agent"], op_payload, "order_product_agent")

    pay_payload = store.get_payment_payload(order_id, op_result["items"])
    result, _ = call_agent(prompts["payment_agent"], pay_payload, "payment_agent")

    errors = validate_payment_output(result)
    assert not errors, errors
    assert result["reconciled"] is True
    assert abs(result["difference_brl"]) <= 0.10


def test_no_items_gives_null_expected_total_but_zero_item_totals(store, prompts):
    # EC_012 — items=[] từ Order & Product Agent. Assert chắc chắn 100%.
    case = load_input_case("EC_012")
    order_id = case["customer_request"]["claimed_order_id"]
    pay_payload = store.get_payment_payload(order_id, [])
    result, _ = call_agent(prompts["payment_agent"], pay_payload, "payment_agent")

    assert result["item_total_brl"] == 0.0
    assert result["freight_total_brl"] == 0.0
    assert result["expected_total_brl"] is None
    assert result["difference_brl"] is None
    assert result["reconciled"] is None
