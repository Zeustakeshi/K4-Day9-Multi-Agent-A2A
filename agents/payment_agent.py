class PaymentAgent:
    name = "payment_agent"
    def __init__(self, store): self.store = store
    def run(self, order_id, order_facts):
        rows = self.store.payments(order_id)
        total = round(sum(float(x["payment_value"]) for x in rows), 2) if rows else 0.0
        expected = None if order_facts["item_total_brl"] is None else round(order_facts["item_total_brl"] + order_facts["freight_total_brl"], 2)
        difference = None if expected is None else round(total - expected, 2)
        return {"payments": rows, "payment_total_brl": total, "expected_total_brl": expected, "difference_brl": difference, "reconciled": None if difference is None else abs(difference) <= 0.10, "payment_types": list(dict.fromkeys(x["payment_type"] for x in rows))}
