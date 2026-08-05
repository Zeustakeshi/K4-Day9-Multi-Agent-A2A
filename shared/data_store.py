import pandas as pd
from shared.constants import CSV_FILES


class DataStore:
    """Read-only CSV access. Agents receive only the domain methods they need."""

    def __init__(self):
        self._tables = {name: pd.read_csv(path) for name, path in CSV_FILES.items()}

    def order(self, order_id):
        rows = self._tables["orders"]
        match = rows[rows.order_id == order_id]
        return None if match.empty else match.iloc[0].to_dict()

    def items(self, order_id):
        return self._tables["items"][self._tables["items"].order_id == order_id].to_dict("records")

    def payments(self, order_id):
        return self._tables["payments"][self._tables["payments"].order_id == order_id].to_dict("records")

    def sellers(self, seller_ids):
        rows = self._tables["sellers"]
        return rows[rows.seller_id.isin(list(seller_ids))].to_dict("records")

    def customer_history(self, customer_id):
        customers = self._tables["customers"]
        customer = customers[customers.customer_id == customer_id]
        if customer.empty:
            return None, []
        unique_id = customer.iloc[0].customer_unique_id
        ids = customers[customers.customer_unique_id == unique_id].customer_id
        orders = self._tables["orders"]
        related = orders[orders.customer_id.isin(ids)].order_id.tolist()
        return unique_id, related

    def products(self, product_ids):
        rows = self._tables["products"]
        return rows[rows.product_id.isin(list(product_ids))].to_dict("records")

    def category_map(self):
        return dict(zip(self._tables["categories"].product_category_name, self._tables["categories"].product_category_name_english))

    def valid_evidence(self, evidence_id):
        parts = evidence_id.split(":")
        if len(parts) == 2 and parts[0] == "order":
            return self.order(parts[1]) is not None
        if len(parts) == 3 and parts[0] == "item":
            return any(str(x["order_item_id"]) == parts[2] for x in self.items(parts[1]))
        if len(parts) == 3 and parts[0] == "payment":
            return any(str(x["payment_sequential"]) == parts[2] for x in self.payments(parts[1]))
        if len(parts) == 2 and parts[0] == "seller":
            return bool(self.sellers([parts[1]]))
        return False
