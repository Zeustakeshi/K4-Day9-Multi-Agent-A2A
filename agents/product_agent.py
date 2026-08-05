class ProductAgent:
    name = "product_agent"
    def __init__(self, store): self.store = store
    def run(self, items):
        products = self.store.products([x["product_id"] for x in items])
        mapping = self.store.category_map()
        names = []
        for p in products:
            raw = p.get("product_category_name")
            if raw and raw not in names: names.append(raw)
        return {"product_ids": [x["product_id"] for x in products][:5], "category_names": [mapping.get(x, x) for x in names][:5]}
