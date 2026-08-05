"""Coordinator Agent - receives a case, dispatches domain agents, applies the
policy decision and assembles the final EC_POLICY_V2 schema-compliant output.

Handoff flow per case:
    coordinator -> customer_agent       (customer identity, order history)
    coordinator -> order_product_agent  (status, items, sellers, totals, products/categories)
    coordinator -> delivery_agent       (delivery variance, seller handoff variance)   [needs items from order_product]
    coordinator -> payment_agent        (payment rows, reconciliation)                [needs totals from order_product]
    coordinator -> policy_agent         (EC_POLICY_V2 decision on the combined facts)
    coordinator -> verifier_agent       (schema/evidence/finance gate before writing)

A local LLM classifies the customer's message intent for the trace; every
scored field is produced by deterministic code so a generation glitch can
never corrupt an output file.
"""
from __future__ import annotations

from typing import Any

from agents.customer_agent import CustomerAgent
from agents.delivery_agent import DeliveryAgent
from agents.order_product_agent import OrderProductAgent
from agents.payment_agent import PaymentAgent
from agents.policy_agent import PolicyAgent
from agents.verifier_agent import VerifierAgent
from services.data_loader import (
    get_customer_repository,
    get_item_repository,
    get_order_repository,
    get_product_repository,
)
from services.model_client import QwenModelClient
from services.policy_engine import PolicyDecision
from shared.constants import (
    MAX_EVIDENCE_IDS,
    MAX_ORDER_IDS,
    MAX_RESPONSIBLE_PARTIES,
    MODEL_NAME,
)
from shared.evidence import (
    item_evidence,
    order_evidence,
    payment_evidence,
    policy_evidence,
    seller_evidence,
)

INTENT_LABELS = (
    "late_delivery",
    "canceled_refund",
    "unavailable_refund",
    "split_payment_check",
    "other",
)


class CoordinatorAgent:
    def __init__(self, use_llm: bool = True) -> None:
        order_repo = get_order_repository()
        item_repo = get_item_repository()
        customer_repo = get_customer_repository()
        product_repo = get_product_repository()

        self.customer_agent = CustomerAgent(customer_repo, order_repo)
        self.order_product_agent = OrderProductAgent(order_repo, item_repo, product_repo)
        self.delivery_agent = DeliveryAgent(order_repo, item_repo)
        self.payment_agent = PaymentAgent()
        self.policy_agent = PolicyAgent()
        self.verifier_agent = VerifierAgent(order_repo, item_repo)
        self.use_llm = use_llm
        self._model_client = QwenModelClient() if use_llm else None

    def classify_intent(self, message: str) -> str:
        """Real local-LLM triage of the customer message; recorded in the trace only."""
        if self._model_client is None:
            return "llm_disabled"
        prompt = (
            "Phân loại yêu cầu của khách hàng vào đúng một nhãn trong danh sách: "
            f"{', '.join(INTENT_LABELS)}. Chỉ trả về nhãn.\n\nYêu cầu: {message}"
        )
        try:
            raw = self._model_client.generate(
                [{"role": "user", "content": prompt}], max_new_tokens=8
            ).lower()
        except Exception:
            return "unclassified"
        for label in INTENT_LABELS:
            if label in raw:
                return label
        return "other"

    def handle_case(self, case: dict[str, Any], trace: Any | None = None) -> dict[str, Any]:
        case_id = case["case_id"]
        order_id = case["customer_request"]["claimed_order_id"]

        def _log(event: str, **fields: Any) -> None:
            if trace is not None:
                trace.log(event, case_id=case_id, **fields)

        _log("case_start", order_id=order_id, policy_version=case.get("policy_version"))

        intent = self.classify_intent(case["customer_request"]["message"])
        _log("llm_intent", agent="coordinator", model=MODEL_NAME, intent=intent)

        _log("handoff", sender="coordinator", recipient="customer_agent", payload={"order_id": order_id})
        customer = self.customer_agent.analyze(order_id)
        _log(
            "finding",
            agent="customer_agent",
            payload={
                "customer_unique_id": customer["customer_unique_id"],
                "related_order_ids": customer["related_order_ids"],
            },
        )

        _log("handoff", sender="coordinator", recipient="order_product_agent", payload={"order_id": order_id})
        order_product = self.order_product_agent.analyze(order_id)
        _log(
            "finding",
            agent="order_product_agent",
            payload={
                "order_status": order_product["order_status"],
                "item_total_brl": order_product["item_total_brl"],
                "freight_total_brl": order_product["freight_total_brl"],
                "seller_ids": order_product["all_seller_ids"],
                "product_ids": order_product["product_ids"],
                "category_names": order_product["category_names"],
            },
        )

        _log("handoff", sender="coordinator", recipient="delivery_agent", payload={"order_id": order_id})
        delivery = self.delivery_agent.analyze(order_id)
        _log(
            "finding",
            agent="delivery_agent",
            payload={
                "delivered_late": delivery["delivered_late"],
                "delivery_variance_hours": delivery["delivery_variance_hours"],
                "late_handoff_seller_ids": delivery["late_handoff_seller_ids"],
            },
        )

        has_items = order_product["item_count"] > 0
        _log(
            "handoff",
            sender="coordinator",
            recipient="payment_agent",
            payload={
                "order_id": order_id,
                "item_total_brl": order_product["item_total_brl"],
                "freight_total_brl": order_product["freight_total_brl"],
                "has_items": has_items,
            },
        )
        payment = self.payment_agent.analyze(
            order_id, order_product["item_total_brl"], order_product["freight_total_brl"], has_items
        )
        _log(
            "finding",
            agent="payment_agent",
            payload={
                "payment_total_brl": payment["payment_total_brl"],
                "payment_count": payment["payment_count"],
                "reconciled": payment["reconciled"],
                "payment_types": payment["payment_types"],
            },
        )

        _log("handoff", sender="coordinator", recipient="policy_agent", payload={"facts": "combined findings"})
        decision = self.policy_agent.decide(order_product, payment, delivery, customer)
        _log(
            "finding",
            agent="policy_agent",
            payload={
                "primary_issue": decision.primary_issue,
                "secondary_issues": decision.secondary_issues,
                "root_cause_code": decision.root_cause_code,
                "recommended_refund_brl": decision.recommended_refund_brl,
                "resolution_actions": decision.resolution_actions,
            },
        )

        output = self._assemble_output(case_id, order_id, order_product, payment, delivery, customer, decision)

        violations = self.verifier_agent.verify(output)
        _log("verify", agent="verifier_agent", violations=violations)
        if violations:
            raise ValueError(f"{case_id}: verifier rejected output: {violations}")

        _log(
            "case_complete",
            primary_issue=decision.primary_issue,
            recommended_refund_brl=decision.recommended_refund_brl,
        )
        return output

    def _assemble_output(
        self,
        case_id: str,
        order_id: str,
        order_product: dict[str, Any],
        payment: dict[str, Any],
        delivery: dict[str, Any],
        customer: dict[str, Any],
        decision: PolicyDecision,
    ) -> dict[str, Any]:
        responsible_sellers = [
            party["party_id"]
            for party in decision.responsible_parties
            if party["party_type"] == "seller"
        ][:MAX_RESPONSIBLE_PARTIES]

        evidence_ids = [order_evidence(order_id)]
        evidence_ids += [item_evidence(order_id, item_id.split(":", 1)[1]) for item_id in order_product["item_ids"]]
        evidence_ids += [payment_evidence(order_id, pid.split(":", 1)[1]) for pid in payment["payment_ids"]]
        evidence_ids += [seller_evidence(seller_id) for seller_id in responsible_sellers]
        evidence_ids.append(policy_evidence(decision.root_cause_code))
        evidence_ids = list(dict.fromkeys(evidence_ids))[:MAX_EVIDENCE_IDS]

        return {
            "case_id": case_id,
            "case_assessment": {
                "primary_issue": decision.primary_issue,
                "secondary_issues": decision.secondary_issues,
                "case_status": decision.case_status,
                "confidence": decision.confidence,
            },
            "affected_entities": {
                "order_ids": [order_id][:MAX_ORDER_IDS],
                "item_ids": order_product["item_ids"],
                "seller_ids": order_product["seller_ids"],
                "payment_ids": payment["payment_ids"],
            },
            "customer_context": {
                "customer_unique_id": customer["customer_unique_id"],
                "related_order_ids": customer["related_order_ids"],
            },
            "product_context": {
                "product_ids": order_product["product_ids"],
                "category_names": order_product["category_names"],
            },
            "delivery_analysis": {
                "delivered_at": delivery["delivered_at"],
                "estimated_delivery_at": delivery["estimated_delivery_at"],
                "carrier_handoff_at": delivery["carrier_handoff_at"],
                "delivery_variance_hours": delivery["delivery_variance_hours"],
                "seller_handoff_analysis": delivery["seller_handoff_analysis"],
                "late_handoff_seller_ids": delivery["late_handoff_seller_ids"],
            },
            "payment_reconciliation": {
                "currency": "BRL",
                "item_total_brl": payment["item_total_brl"],
                "freight_total_brl": payment["freight_total_brl"],
                "expected_total_brl": payment["expected_total_brl"],
                "payment_total_brl": payment["payment_total_brl"],
                "difference_brl": payment["difference_brl"],
                "reconciled": payment["reconciled"],
                "payment_types": payment["payment_types"],
            },
            "root_cause_analysis": {
                "ranked_causes": [{"cause_code": decision.root_cause_code, "rank": 1}],
                "responsible_parties": decision.responsible_parties,
            },
            "evidence_ids": evidence_ids,
            "financial_resolution": {
                "currency": "BRL",
                "recommended_refund_brl": decision.recommended_refund_brl,
            },
            "resolution_actions": decision.resolution_actions,
        }
