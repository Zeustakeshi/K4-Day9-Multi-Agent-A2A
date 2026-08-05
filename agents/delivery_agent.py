from datetime import datetime
from shared.schemas import Handoff, money

def dt(s):
    try: return datetime.strptime(s, "%Y-%m-%d %H:%M:%S") if s else None
    except (TypeError, ValueError): return None

class DeliveryAgent:
    name = "delivery"
    def __init__(self, repos, trace): self.r, self.trace = repos, trace
    def run(self, case_id, order_facts):
        o, rows = order_facts["order"], order_facts["rows"]
        delivered, estimated, carrier = o.get("order_delivered_customer_date"), o.get("order_estimated_delivery_date"), o.get("order_delivered_carrier_date")
        d, e = dt(delivered), dt(estimated)
        variance = round((d-e).total_seconds()/3600, 2) if d and e else None
        by_seller = []
        sellers = []
        for seller in dict.fromkeys(x["seller_id"] for x in rows):
            limits = [dt(x.get("shipping_limit_date")) for x in rows if x["seller_id"] == seller and dt(x.get("shipping_limit_date"))]
            hv = round((dt(carrier)-min(limits)).total_seconds()/3600, 2) if carrier and limits and dt(carrier) else None
            late = hv is not None and hv > 0
            by_seller.append({"seller_id": seller, "shipping_limit_at": min(limits).strftime("%Y-%m-%d %H:%M:%S") if limits else None, "handoff_variance_hours": hv, "late_handoff": late})
            if late: sellers.append(seller)
        facts = {"delivered_at": delivered or None, "estimated_delivery_at": estimated or None, "carrier_handoff_at": carrier or None, "delivery_variance_hours": variance, "seller_handoff_analysis": by_seller, "late_handoff_seller_ids": sellers[:3], "delivery_late": variance is not None and variance > 0}
        h = Handoff(self.name, case_id, facts, [f"seller:{x}" for x in sellers]); self.trace.emit("finding", agent=self.name, case_id=case_id, facts=facts); return h
