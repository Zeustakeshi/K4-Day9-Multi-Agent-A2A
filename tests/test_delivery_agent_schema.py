"""Test schema/nghiệp vụ Delivery Agent — QUAN TRỌNG NHẤT (per-seller handoff variance)."""

from common.llm_client import call_agent
from common.schema import validate_delivery_output
from tests.conftest import load_input_case


def _delivery_payload_from_order_product(op_result):
    return {
        "order_delivered_carrier_date": op_result.get("order_delivered_carrier_date"),
        "order_delivered_customer_date": op_result.get("order_delivered_customer_date"),
        "order_estimated_delivery_date": op_result.get("order_estimated_delivery_date"),
        "items": op_result.get("items", []),
        "sellers": op_result.get("sellers", []),
    }


def test_single_seller_late_handoff(store, prompts):
    # EC_002 — order_id eb09635680fadffb33358e40b05c9029, 1 seller, seller trễ hạn.
    case = load_input_case("EC_002")
    order_id = case["customer_request"]["claimed_order_id"]
    op_payload = store.get_order_product_payload(order_id)
    op_result, _ = call_agent(prompts["order_product_agent"], op_payload, "order_product_agent")

    payload = _delivery_payload_from_order_product(op_result)
    result, _ = call_agent(prompts["delivery_agent"], payload, "delivery_agent")

    errors = validate_delivery_output(result)
    assert not errors, errors
    assert len(result["seller_handoff_analysis"]) == 1
    seller = result["seller_handoff_analysis"][0]
    assert seller["late_handoff"] is True
    assert 0.9 <= seller["handoff_variance_hours"] <= 1.2


def test_canceled_order_has_null_delivery_variance(store, prompts):
    # EC_004 — canceled, không có order_delivered_customer_date
    case = load_input_case("EC_004")
    order_id = case["customer_request"]["claimed_order_id"]
    op_payload = store.get_order_product_payload(order_id)
    op_result, _ = call_agent(prompts["order_product_agent"], op_payload, "order_product_agent")

    payload = _delivery_payload_from_order_product(op_result)
    result, _ = call_agent(prompts["delivery_agent"], payload, "delivery_agent")

    assert result["delivery_variance_hours"] is None


def test_synthetic_two_sellers_independent_handoff():
    """Test SYNTHETIC bắt buộc — không có case thật nào phủ được tình huống này.

    Seller A: shipping_limit_date sớm hơn carrier_handoff -> trễ.
    Seller B: shipping_limit_date muộn hơn/bằng carrier_handoff -> không trễ.
    """
    from coordinator import load_prompts

    prompts = load_prompts()
    payload = {
        "order_delivered_carrier_date": "2018-05-10 12:00:00",
        "order_delivered_customer_date": "2018-05-15 12:00:00",
        "order_estimated_delivery_date": "2018-05-14 12:00:00",
        "items": [
            {
                "order_item_id": 1,
                "product_id": "p1",
                "seller_id": "SELLER_A_LATE",
                "price": 50.0,
                "freight_value": 10.0,
                "shipping_limit_date": "2018-05-08 12:00:00",
            },
            {
                "order_item_id": 2,
                "product_id": "p2",
                "seller_id": "SELLER_B_ONTIME",
                "price": 30.0,
                "freight_value": 5.0,
                "shipping_limit_date": "2018-05-11 12:00:00",
            },
        ],
        "sellers": [{"seller_id": "SELLER_A_LATE"}, {"seller_id": "SELLER_B_ONTIME"}],
    }
    result, _ = call_agent(prompts["delivery_agent"], payload, "delivery_agent")

    assert len(result["seller_handoff_analysis"]) == 2
    by_seller = {s["seller_id"]: s for s in result["seller_handoff_analysis"]}
    assert by_seller["SELLER_A_LATE"]["late_handoff"] is True
    assert by_seller["SELLER_B_ONTIME"]["late_handoff"] is False
    assert result["late_handoff_seller_ids"] == ["SELLER_A_LATE"]
