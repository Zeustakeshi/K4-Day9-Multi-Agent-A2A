class VerifierAgent:
    name = "verifier_agent"
    def __init__(self, store): self.store = store
    def verify(self, output, facts):
        errors = []
        if output["case_id"] != facts["case_id"]: errors.append("case_id mismatch")
        for key, cap in (("order_ids", 5), ("item_ids", 5), ("seller_ids", 3), ("payment_ids", 5), ("related_order_ids", 5), ("product_ids", 5), ("category_names", 5), ("evidence_ids", 20), ("resolution_actions", 5)):
            if len(output.get("affected_entities", {}).get(key, output.get("customer_context", {}).get(key, output.get("product_context", {}).get(key, output.get(key, []))))) > cap: errors.append(f"{key} cap")
        if not 0 <= output["case_assessment"]["confidence"] <= 1: errors.append("confidence")
        for evidence in output["evidence_ids"]:
            if not evidence.startswith("policy:") and not self.store.valid_evidence(evidence): errors.append(f"invalid evidence {evidence}")
        expected = facts["decision"]["refund"]
        if output["financial_resolution"]["recommended_refund_brl"] != expected: errors.append("refund mismatch")
        if errors: raise ValueError("Verifier hard gate failed: " + "; ".join(errors))
        return {"status": "pass", "violations": []}
