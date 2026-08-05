from decimal import Decimal
from shared.constants import MAX, ROOT_CAUSES
from shared.evidence import evidence_exists, valid_format

SCHEMA = {"case_id","case_assessment","affected_entities","customer_context","product_context","delivery_analysis","payment_reconciliation","root_cause_analysis","evidence_ids","financial_resolution","resolution_actions"}
class VerifierAgent:
    name = "verifier"
    def __init__(self, repos, trace): self.r, self.trace = repos, trace
    def verify(self, output):
        v=[]
        if set(output) != SCHEMA: v.append("output schema keys")
        a=output.get("case_assessment",{}); p=output.get("payment_reconciliation",{}); fin=output.get("financial_resolution",{})
        if a.get("case_status") not in {"action_required","no_action"}: v.append("invalid case_status")
        if not isinstance(a.get("confidence"), (int,float)) or not 0 <= a.get("confidence") <= 1: v.append("invalid confidence")
        for key, section in [("order_ids",output.get("affected_entities",{})),("item_ids",output.get("affected_entities",{})),("seller_ids",output.get("affected_entities",{})),("payment_ids",output.get("affected_entities",{})),("related_order_ids",output.get("customer_context",{})),("product_ids",output.get("product_context",{})),("category_names",output.get("product_context",{})),("evidence_ids",output),("resolution_actions",output)]:
            if len(section.get(key,[])) > MAX[key]: v.append(f"array cap: {key}")
        order_id=(output.get("affected_entities",{}).get("order_ids") or [None])[0]
        if order_id and order_id not in self.r.orders.by_id: v.append("unknown order")
        for e in output.get("evidence_ids",[]):
            if not valid_format(e) or not evidence_exists(e,{"orders":self.r.orders,"items":self.r.items,"payments":self.r.payments,"sellers":self.r.sellers}): v.append(f"invalid evidence: {e}")
        issue=a.get("primary_issue"); refund=Decimal(str(fin.get("recommended_refund_brl",-1)))
        expected = {"canceled_order_paid":Decimal(str(p.get("payment_total_brl",0))),"unavailable_order_paid":Decimal(str(p.get("payment_total_brl",0))),"late_delivery_seller":Decimal(str(p.get("freight_total_brl",0))),"late_delivery_logistics":Decimal(str(p.get("freight_total_brl",0))),"valid_split_payment":Decimal("0"),"unsupported_late_claim":Decimal("0")}.get(issue)
        if expected is None or refund != expected.quantize(Decimal("0.01")): v.append("refund mismatch")
        if (refund > 0) != (a.get("case_status") == "action_required"): v.append("status/refund mismatch")
        if output.get("affected_entities",{}).get("order_ids") != ([order_id] if order_id else []): v.append("affected order")
        if p.get("expected_total_brl") is None and (p.get("difference_brl") is not None or p.get("reconciled") is not None): v.append("null handling")
        self.trace.emit("verify", agent=self.name, case_id=output.get("case_id"), passed=not v, violations=v)
        return not v, v
