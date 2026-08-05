class DeliveryAgent:
    name = "delivery_agent"
    def run(self, order, handoffs):
        delivered = order.get("order_delivered_customer_date")
        estimated = order.get("order_estimated_delivery_date")
        variance = self._hours(delivered, estimated)
        return {"delivered_at": delivered, "estimated_delivery_at": estimated, "carrier_handoff_at": order.get("order_delivered_carrier_date"), "delivery_variance_hours": variance, "delivery_late": None if variance is None else variance > 0, "seller_handoff_analysis": handoffs}
    @staticmethod
    def _hours(a, b):
        if not a or not b: return None
        import pandas as pd
        return round((pd.Timestamp(a) - pd.Timestamp(b)).total_seconds() / 3600, 2)
