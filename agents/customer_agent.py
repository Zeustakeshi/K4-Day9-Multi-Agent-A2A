from shared.schemas import Handoff

class CustomerAgent:
    name = "customer"
    def __init__(self, repos, trace): self.r, self.trace = repos, trace
    def run(self, case_id, order_id):
        order = self.r.orders.get(order_id); customer_id = order.get("customer_id") if order else None
        customer = self.r.customers.get(customer_id) if customer_id else None
        unique = customer.get("customer_unique_id") if customer else None
        related = []
        if unique:
            ids = {r["customer_id"] for r in self.r.customers.rows if r.get("customer_unique_id") == unique}
            related = [o["order_id"] for o in self.r.orders.rows if o.get("customer_id") in ids and o["order_id"] != order_id][:5]
        h = Handoff(self.name, case_id, {"customer_unique_id": unique, "related_order_ids": related})
        self.trace.emit("finding", agent=self.name, case_id=case_id, facts=h.facts); return h
