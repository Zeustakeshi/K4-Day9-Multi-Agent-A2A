from decimal import Decimal
from shared.schemas import Handoff, money

class OrderProductAgent:
    name = "order_product"
    def __init__(self, repos, trace): self.r, self.trace = repos, trace
    def run(self, case_id, order_id):
        order = self.r.orders.get(order_id) or {}
        rows = [x for x in self.r.items.rows if x.get("order_id") == order_id]
        item_ids = [f"{order_id}:{x['order_item_id']}" for x in rows]
        seller_ids = list(dict.fromkeys(x["seller_id"] for x in rows))
        product_ids = list(dict.fromkeys(x["product_id"] for x in rows))
        cats = []
        for x in rows:
            p = self.r.products.get(x["product_id"]) or {}; raw = p.get("product_category_name")
            tr = self.r.translation.get(raw) if raw else None; cat = (tr or {}).get("product_category_name_english") or raw
            if cat and cat not in cats: cats.append(cat)
        facts = {"order_status": order.get("order_status"), "order": order, "rows": rows, "item_ids": item_ids[:5], "seller_ids": seller_ids[:3], "product_ids": product_ids[:5], "category_names": cats[:5], "item_total_brl": money(sum((Decimal(x["price"]) for x in rows), Decimal(0))), "freight_total_brl": money(sum((Decimal(x["freight_value"]) for x in rows), Decimal(0))), "item_count": len(rows), "seller_count": len(seller_ids), "category_count": len(cats)}
        h = Handoff(self.name, case_id, facts, [f"order:{order_id}"] + [f"item:{x}" for x in item_ids]); self.trace.emit("finding", agent=self.name, case_id=case_id, facts={k:v for k,v in facts.items() if k not in ("rows","order")}); return h
