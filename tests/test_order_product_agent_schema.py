"""Test schema output của Order & Product Agent — gọi LLM thật qua OpenRouter."""

from common.llm_client import call_agent
from common.schema import validate_order_product_output
from tests.conftest import load_input_case


def test_normal_order_has_full_schema(store, prompts):
    case = load_input_case("EC_002")
    order_id = case["customer_request"]["claimed_order_id"]
    payload = store.get_order_product_payload(order_id)
    result, _ = call_agent(prompts["order_product_agent"], payload, "order_product_agent")

    errors = validate_order_product_output(result)
    assert not errors, errors
    assert isinstance(result["items"], list)
    assert isinstance(result["sellers"], list)
    assert isinstance(result["products"], list)
    assert isinstance(result["categories"], list)
    assert isinstance(result["multi_item_order"], bool)
    assert isinstance(result["multi_seller_order"], bool)
    assert isinstance(result["multiple_categories"], bool)


def test_order_with_no_items_returns_empty_everything(store, prompts):
    # EC_012 — order_status=unavailable, không có item nào. Assert NGHIỆP VỤ chắc
    # chắn đúng 100% (không có ambiguity), LLM PHẢI trả đúng mọi lần.
    case = load_input_case("EC_012")
    order_id = case["customer_request"]["claimed_order_id"]
    payload = store.get_order_product_payload(order_id)
    result, _ = call_agent(prompts["order_product_agent"], payload, "order_product_agent")

    assert result["items"] == []
    assert result["sellers"] == []
    assert result["products"] == []
    assert result["categories"] == []
    assert result["multi_item_order"] is False
    assert result["multi_seller_order"] is False
    assert result["multiple_categories"] is False
