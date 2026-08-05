from shared.evidence import build_evidence
from shared.schemas import CaseInput
from .customer_agent import CustomerAgent
from .order_product_agent import OrderProductAgent
from .payment_agent import PaymentAgent
from .delivery_agent import DeliveryAgent
from .policy_agent import PolicyAgent

class CoordinatorAgent:
    def __init__(self, repos, trace, model=None):
        self.r, self.trace, self.model = repos, trace, model
        self.customer, self.order, self.payment, self.delivery = CustomerAgent(repos, trace), OrderProductAgent(repos, trace), PaymentAgent(repos, trace), DeliveryAgent(repos, trace)
        self.policy = PolicyAgent(trace)
    def run(self, raw):
        c = CaseInput(raw["case_id"], raw["customer_request"]["claimed_order_id"], raw["customer_request"], raw["investigation_scope"], raw.get("policy_version", "EC_POLICY_V2")); self.trace.emit("handoff", from_agent="coordinator", to_agent="customer", case_id=c.case_id)
        ch = self.customer.run(c.case_id, c.claimed_order_id); oh = self.order.run(c.case_id, c.claimed_order_id); ph = self.payment.run(c.case_id, c.claimed_order_id, oh.facts); dh = self.delivery.run(c.case_id, oh.facts)
        facts = {**oh.facts, **ph.facts, **dh.facts, **ch.facts}; self.trace.emit("handoff", from_agent="coordinator", to_agent="policy", case_id=c.case_id)
        pol = self.policy.run(c.case_id, facts).facts
        if self.model:
            # LLM is deliberately limited to intent/narration; all structured facts
            # and the policy result above remain deterministic and authoritative.
            self.trace.emit("llm_attempt", case_id=c.case_id)
            narration = self.model.narrate(f"Classify this e-commerce dispute intent for case {c.case_id}: {c.customer_request.get('message', '')}")
            self.trace.emit("llm_complete" if narration else "llm_unavailable", case_id=c.case_id)
        item_ids, payment_ids = oh.facts["item_ids"], ph.facts["payment_ids"]
        evidence = build_evidence(c.claimed_order_id, item_ids, payment_ids, pol["responsible_parties"] and [x["party_id"] for x in pol["responsible_parties"] if x["party_type"] == "seller"] or [], pol["ranked_causes"][0]["cause_code"])
        out = {"case_id": c.case_id, "case_assessment": {"primary_issue":pol["primary_issue"],"secondary_issues":pol["secondary_issues"],"case_status":pol["case_status"],"confidence":pol["confidence"]}, "affected_entities":{"order_ids":[c.claimed_order_id],"item_ids":item_ids,"seller_ids":oh.facts["seller_ids"],"payment_ids":payment_ids}, "customer_context":{"customer_unique_id":ch.facts["customer_unique_id"],"related_order_ids":ch.facts["related_order_ids"]}, "product_context":{"product_ids":oh.facts["product_ids"],"category_names":oh.facts["category_names"]}, "delivery_analysis":{k:dh.facts[k] for k in ("delivered_at","estimated_delivery_at","carrier_handoff_at","delivery_variance_hours","seller_handoff_analysis","late_handoff_seller_ids")}, "payment_reconciliation":{"currency":"BRL","item_total_brl":oh.facts["item_total_brl"],"freight_total_brl":oh.facts["freight_total_brl"],"expected_total_brl":ph.facts["expected_total_brl"],"payment_total_brl":ph.facts["payment_total_brl"],"difference_brl":ph.facts["difference_brl"],"reconciled":ph.facts["reconciled"],"payment_types":ph.facts["payment_types"]}, "root_cause_analysis":{"ranked_causes":pol["ranked_causes"],"responsible_parties":pol["responsible_parties"]}, "evidence_ids":evidence[:20], "financial_resolution":{"currency":"BRL","recommended_refund_brl":float(pol["refund"])}, "resolution_actions":pol["actions"]}
        return out
