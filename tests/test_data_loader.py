"""Test hạ tầng đọc CSV / cắt lọc dữ liệu thô (common/data_loader.py).

Đây là test code thuần (không gọi LLM) vì data_loader chỉ là hạ tầng.
"""

import ast
import inspect
from pathlib import Path

import pytest

from common.data_loader import DataStore

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def store():
    return DataStore()


def test_order_product_payload_structure(store):
    # EC_002 order_id, có 1 item / 1 seller / 1 product
    payload = store.get_order_product_payload("eb09635680fadffb33358e40b05c9029")
    assert payload["order_row"]["order_id"] == "eb09635680fadffb33358e40b05c9029"
    assert len(payload["order_items_rows"]) == 1
    assert payload["order_items_rows"][0]["order_item_id"] == 1
    assert "price" in payload["order_items_rows"][0]
    assert "freight_value" in payload["order_items_rows"][0]
    assert "shipping_limit_date" in payload["order_items_rows"][0]
    assert len(payload["sellers_rows"]) == 1
    assert len(payload["products_rows"]) == 1


def test_order_with_no_items_returns_empty_arrays_not_error(store):
    # EC_012 order_id — order_status=unavailable, không có item nào
    payload = store.get_order_product_payload("73628c6d02ed8f6134d9752cd7b83c2a")
    assert payload["order_items_rows"] == []
    assert payload["sellers_rows"] == []
    assert payload["products_rows"] == []


def test_customer_payload_does_not_exclude_current_order(store):
    # EC_047 — repeat customer thật, hạ tầng KHÔNG được tự loại trừ order hiện tại
    # (việc loại trừ là của Customer Agent, không phải hạ tầng)
    payload = store.get_customer_payload("2cfc79d9582e9135c0a9b61fa60e6b21")
    order_ids = [r["order_id"] for r in payload["orders_rows_for_related_customers"]]
    assert "2cfc79d9582e9135c0a9b61fa60e6b21" in order_ids
    assert len(payload["all_customer_rows_same_unique_id"]) >= 1


def test_payment_payload_passthrough_items(store):
    fake_items = [{"order_item_id": 1, "price": 10.0, "freight_value": 2.0}]
    payload = store.get_payment_payload("eb09635680fadffb33358e40b05c9029", fake_items)
    assert payload["items"] == fake_items
    assert isinstance(payload["order_payments_rows"], list)


def test_data_loader_has_no_business_logic():
    """Assert quan trọng: hạ tầng KHÔNG được có sum()/datetime so sánh/if-elif nghiệp vụ."""
    src = (ROOT / "common" / "data_loader.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    forbidden_calls = {"sum"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in forbidden_calls, f"data_loader.py gọi {node.func.id}() — vi phạm kiến trúc"
    assert "import datetime" not in src
    assert "from datetime" not in src
