"""Offline checks for schema strictness and non-secret model metadata."""

import json
from pathlib import Path

from ecommerce_a2a.config import (
    MODEL_NAME,
    MODEL_PARAMETER_SIZE,
    OPENROUTER_BASE_URL,
    PROVIDER_NAME,
)
from ecommerce_a2a.prompts import POLICY_TEXT
from ecommerce_a2a.schemas import (
    CaseOutput,
    CustomerFinding,
    DeliveryFinding,
    DomainInvestigationFinding,
    InvestigationPlan,
    OrderProductFinding,
    PaymentFinding,
    PaymentReconciliation,
    PolicyDecision,
    VerificationResult,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
AGENT_RESPONSE_MODELS = (
    InvestigationPlan,
    CustomerFinding,
    OrderProductFinding,
    PaymentFinding,
    DeliveryFinding,
    DomainInvestigationFinding,
    PolicyDecision,
    CaseOutput,
    VerificationResult,
)


def test_model_is_declared_in_source_and_metadata() -> None:
    metadata = json.loads(
        (PROJECT_ROOT / "logging" / "metadata.json").read_text(encoding="utf-8")
    )
    assert PROVIDER_NAME == "OpenRouter"
    assert OPENROUTER_BASE_URL == "https://openrouter.ai/api/v1"
    assert MODEL_NAME == "openrouter/free"
    assert MODEL_PARAMETER_SIZE == "8B"
    assert metadata["model"]["name"] == MODEL_NAME
    assert metadata["model"]["parameter_size"] == MODEL_PARAMETER_SIZE
    assert "api_key" not in json.dumps(metadata).lower()


def test_final_schema_forbids_extra_fields() -> None:
    schema = CaseOutput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(CaseOutput.model_fields)


def test_every_agent_schema_is_closed_and_fully_required() -> None:
    for model in AGENT_RESPONSE_MODELS:
        schema = model.model_json_schema()
        objects = (schema, *schema.get("$defs", {}).values())
        object_nodes = tuple(filter(lambda node: node.get("type") == "object", objects))
        assert all(
            map(lambda node: node.get("additionalProperties") is False, object_nodes)
        )
        assert all(
            map(
                lambda node: set(node.get("properties", {}))
                == set(node.get("required", ())),
                object_nodes,
            )
        )


def test_nullable_payment_fields_remain_required() -> None:
    schema = PaymentReconciliation.model_json_schema()
    required = set(schema["required"])
    assert "expected_total_brl" in required
    assert "difference_brl" in required
    assert "reconciled" in required


def test_policy_prompt_contains_all_primary_rules() -> None:
    primary_rules = (
        "canceled_order_paid",
        "unavailable_order_paid",
        "late_delivery_seller",
        "late_delivery_logistics",
        "valid_split_payment",
        "unsupported_late_claim",
    )
    assert all(map(lambda rule: rule in POLICY_TEXT, primary_rules))
