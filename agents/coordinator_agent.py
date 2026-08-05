import json
from datetime import datetime, timezone

class CoordinatorAgent:
    def __init__(self, store, llm, customer, order_product, payment, delivery, product, policy, verifier, trace):
        self.store, self.llm, self.customer, self.order_product = store, llm, customer, order_product
        self.payment, self.delivery, self.product, self.policy, self.verifier, self.trace = payment, delivery, product, policy, verifier, trace
    def run_case(self, case):
        case_id = case["case_id"]; order_id = case["customer_request"]["claimed_order_id"]
        order_facts = self.order_product.run(order_id)
        order = order_facts["order"]
        if order is None: raise ValueError(f"Order không tồn tại: {order_id}")
        customer = self.customer.run(order); product = self.product.run(order_facts["items"])
        payments = self.payment.run(order_id, order_facts); delivery = self.delivery.run(order, order_facts["handoffs"])
        facts = {"case_id": case_id, "order_status": order["order_status"], "items": order_facts["items"], "payments": payments["payments"], "item_total_brl": order_facts["item_total_brl"], "freight_total_brl": order_facts["freight_total_brl"], "payment_total_brl": payments["payment_total_brl"], "expected_total_brl": payments["expected_total_brl"], "difference_brl": payments["difference_brl"], "reconciled": payments["reconciled"], "delivery_late": delivery["delivery_late"], "late_handoff_seller_ids": order_facts["late_handoff_seller_ids"], "repeat_customer": customer["repeat_customer"], "category_names": product["category_names"]}
        decision = self.policy.run(facts); facts["decision"] = decision
        item_ids = [f"{order_id}:{x['order_item_id']}" for x in order_facts["items"]][:5]
        payment_ids = [f"{order_id}:{x['payment_sequential']}" for x in payments["payments"]][:5]
        evidence = [f"order:{order_id}"] + [f"item:{x}" for x in item_ids] + [f"payment:{x}" for x in payment_ids] + [f"seller:{x}" for x in order_facts["late_handoff_seller_ids"]]
        evidence.append(f"policy:{decision['cause']}")
        output = {"case_id": case_id, "case_assessment": {"primary_issue": decision["primary_issue"], "secondary_issues": decision["secondary_issues"], "case_status": decision["case_status"], "confidence": 1.0}, "affected_entities": {"order_ids": [order_id], "item_ids": item_ids, "seller_ids": order_facts["seller_ids"][:3], "payment_ids": payment_ids}, "customer_context": {"customer_unique_id": customer["customer_unique_id"], "related_order_ids": customer["related_order_ids"]}, "product_context": product, "delivery_analysis": delivery, "payment_reconciliation": {"currency": "BRL", "item_total_brl": order_facts["item_total_brl"], "freight_total_brl": order_facts["freight_total_brl"], "expected_total_brl": payments["expected_total_brl"], "payment_total_brl": payments["payment_total_brl"], "difference_brl": payments["difference_brl"], "reconciled": payments["reconciled"], "payment_types": payments["payment_types"]}, "root_cause_analysis": {"ranked_causes": [{"cause_code": decision["cause"], "rank": 1}], "responsible_parties": decision["parties"]}, "evidence_ids": evidence[:20], "financial_resolution": {"currency": "BRL", "recommended_refund_brl": decision["refund"]}, "resolution_actions": decision["actions"]}
        self.verifier.verify(output, facts)
        narration = self.llm.narrate({"primary_issue": decision["primary_issue"], "status": order["order_status"], "delivery_late": delivery["delivery_late"], "reconciled": payments["reconciled"]})
        return output, narration
