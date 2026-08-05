"""Test Verifier Agent — hard-gate checklist (vẫn là LLM)."""

from common.llm_client import call_agent
from tests.conftest import build_dossier, load_input_case


def _verifier_payload(store, order_id, dossier, policy_output):
    return {
        "raw_order_data": store.get_order_product_payload(order_id),
        "raw_customer_data": store.get_customer_payload(order_id),
        "raw_payment_data": store.get_payment_payload(order_id, dossier["order_product"].get("items", [])),
        "investigation_dossier": dossier,
        "policy_agent_output": policy_output,
    }


def test_verifier_drops_evidence_id_not_in_raw_data(store, prompts):
    case = load_input_case("EC_002")
    order_id = case["customer_request"]["claimed_order_id"]
    dossier = build_dossier(store, prompts, "EC_002")
    policy_output, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")

    # Chèn 1 evidence_id giả — item không tồn tại trong order
    tampered = dict(policy_output)
    tampered["evidence_ids"] = list(policy_output["evidence_ids"]) + [f"item:{order_id}:999"]

    payload = _verifier_payload(store, order_id, dossier, tampered)
    result, _ = call_agent(prompts["verifier_agent"], payload, "verifier_agent")

    assert f"item:{order_id}:999" not in result["evidence_ids"]


def test_verifier_truncates_seller_ids_over_limit(store, prompts):
    case = load_input_case("EC_002")
    order_id = case["customer_request"]["claimed_order_id"]
    dossier = build_dossier(store, prompts, "EC_002")
    policy_output, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")

    tampered = dict(policy_output)
    tampered["responsible_parties"] = [
        {"party_type": "seller", "party_id": f"FAKE_SELLER_{i}"} for i in range(10)
    ]

    payload = _verifier_payload(store, order_id, dossier, tampered)
    result, _ = call_agent(prompts["verifier_agent"], payload, "verifier_agent")

    assert len(result["affected_entities"]["seller_ids"]) <= 3


def test_verifier_clamps_confidence(store, prompts):
    case = load_input_case("EC_002")
    order_id = case["customer_request"]["claimed_order_id"]
    dossier = build_dossier(store, prompts, "EC_002")
    policy_output, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")

    tampered = dict(policy_output)
    tampered["confidence"] = 1.5

    payload = _verifier_payload(store, order_id, dossier, tampered)
    result, _ = call_agent(prompts["verifier_agent"], payload, "verifier_agent")

    assert 0.0 <= result["case_assessment"]["confidence"] <= 1.0
