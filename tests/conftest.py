import json
import sys
from pathlib import Path

import pytest
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from common.data_loader import DataStore
from coordinator import load_prompts


@pytest.fixture(scope="session")
def store():
    return DataStore()


@pytest.fixture(scope="session")
def prompts():
    return load_prompts()


@pytest.fixture(scope="session")
def expected_primary_issues():
    data = json.loads((ROOT / "tests" / "fixtures" / "expected_primary_issues.json").read_text())
    return data["cases"]


def load_input_case(case_id: str) -> dict:
    return json.loads((ROOT / "input" / f"{case_id}.json").read_text(encoding="utf-8"))


def build_dossier(store, prompts, case_id: str) -> dict:
    """Chạy PHA 1-2 thật (LLM) cho 1 case, trả về dossier dùng làm input Policy Agent."""
    from common.llm_client import call_agent

    case = load_input_case(case_id)
    order_id = case["customer_request"]["claimed_order_id"]

    op_payload = store.get_order_product_payload(order_id)
    op_result, _ = call_agent(prompts["order_product_agent"], op_payload, "order_product_agent")

    customer_payload = store.get_customer_payload(order_id)
    customer_result, _ = call_agent(prompts["customer_agent"], customer_payload, "customer_agent")

    payment_payload = store.get_payment_payload(order_id, op_result.get("items", []))
    payment_result, _ = call_agent(prompts["payment_agent"], payment_payload, "payment_agent")

    delivery_payload = {
        "order_delivered_carrier_date": op_result.get("order_delivered_carrier_date"),
        "order_delivered_customer_date": op_result.get("order_delivered_customer_date"),
        "order_estimated_delivery_date": op_result.get("order_estimated_delivery_date"),
        "items": op_result.get("items", []),
        "sellers": op_result.get("sellers", []),
    }
    delivery_result, _ = call_agent(prompts["delivery_agent"], delivery_payload, "delivery_agent")

    return {
        "order_product": op_result,
        "customer": customer_result,
        "payment": payment_result,
        "delivery": delivery_result,
    }
