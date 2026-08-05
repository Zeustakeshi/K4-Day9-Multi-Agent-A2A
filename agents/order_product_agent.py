class OrderProductAgent:
    name = "order_product_agent"
    def __init__(self, store): self.store = store
    def run(self, order_id):
        order = self.store.order(order_id)
        if order:
            order = {k: (None if self._missing(v) else v) for k, v in order.items()}
        items = self.store.items(order_id) if order else []
        items = [{k: (None if self._missing(v) else v) for k, v in row.items()} for row in items]
        seller_ids = list(dict.fromkeys(x["seller_id"] for x in items))
        seller_rows = {x["seller_id"]: x for x in self.store.sellers(seller_ids)}
        item_total = round(sum(float(x["price"]) for x in items), 2) if items else None
        freight = round(sum(float(x["freight_value"]) for x in items), 2) if items else None
        handoffs = []
        carrier = order.get("order_delivered_carrier_date") if order else None
        for seller_id in seller_ids:
            limits = [x["shipping_limit_date"] for x in items if x["seller_id"] == seller_id]
            limit = min(limits) if limits else None
            late = bool(carrier and limit and carrier > limit)
            handoffs.append({"seller_id": seller_id, "shipping_limit_at": limit, "handoff_variance_hours": self._hours(carrier, limit), "late_handoff": late})
        return {"order": order, "items": items, "seller_ids": seller_ids, "item_total_brl": item_total, "freight_total_brl": freight, "seller_rows": seller_rows, "handoffs": handoffs, "late_handoff_seller_ids": [x["seller_id"] for x in handoffs if x["late_handoff"]]}
    @staticmethod
    def _hours(a, b):
        if not a or not b: return None
        import pandas as pd
        return round((pd.Timestamp(a) - pd.Timestamp(b)).total_seconds() / 3600, 2)

    @staticmethod
    def _missing(value):
        import pandas as pd
        return pd.isna(value)
