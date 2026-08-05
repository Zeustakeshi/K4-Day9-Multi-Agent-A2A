from decimal import Decimal
from shared.schemas import Handoff, money

class PaymentAgent:
    name = "payment"
    def __init__(self, repos, trace): self.r, self.trace = repos, trace
    def run(self, case_id, order_id, order_facts):
        rows = [x for x in self.r.payments.rows if x.get("order_id") == order_id]
        total = sum((Decimal(x["payment_value"]) for x in rows), Decimal(0))
        ids = [f"{order_id}:{x['payment_sequential']}" for x in rows]
        types = list(dict.fromkeys(x["payment_type"] for x in rows))
        has_items = order_facts["item_count"] > 0; expected = (Decimal(str(order_facts["item_total_brl"])) + Decimal(str(order_facts["freight_total_brl"]))) if has_items else None
        diff = (total - expected) if expected is not None else None
        facts = {"payment_total_brl": money(total), "payment_row_count": len(rows), "payment_ids": ids[:5], "payment_types": types, "expected_total_brl": money(expected) if expected is not None else None, "difference_brl": money(diff) if diff is not None else None, "reconciled": abs(diff) <= Decimal("0.10") if diff is not None else None}
        h = Handoff(self.name, case_id, facts, [f"payment:{x}" for x in ids]); self.trace.emit("finding", agent=self.name, case_id=case_id, facts=facts); return h
