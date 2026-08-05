class CustomerAgent:
    name = "customer_agent"
    def __init__(self, store): self.store = store
    def run(self, order):
        unique_id, related = self.store.customer_history(order["customer_id"])
        return {"customer_unique_id": unique_id, "related_order_ids": [x for x in related if x != order["order_id"]][:5], "repeat_customer": len(related) > 1}
