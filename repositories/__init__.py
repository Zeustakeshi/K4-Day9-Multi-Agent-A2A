"""Named repository package for the six CSV domains."""
from pathlib import Path
from repositories.csv_repository import CsvRepository

class OrdersRepository(CsvRepository): pass
class CustomersRepository(CsvRepository): pass
class ItemsRepository(CsvRepository): pass
class ProductsRepository(CsvRepository): pass
class SellersRepository(CsvRepository): pass
class PaymentsRepository(CsvRepository): pass

class Repositories:
    def __init__(self, data_dir: Path):
        self.orders = OrdersRepository(data_dir / "olist_orders_dataset.csv", "order_id")
        self.customers = CustomersRepository(data_dir / "olist_customers_dataset.csv", "customer_id")
        self.items = ItemsRepository(data_dir / "olist_order_items_dataset.csv")
        self.products = ProductsRepository(data_dir / "olist_products_dataset.csv", "product_id")
        self.sellers = SellersRepository(data_dir / "olist_sellers_dataset.csv", "seller_id")
        self.payments = PaymentsRepository(data_dir / "olist_order_payments_dataset.csv")
        self.translation = CsvRepository(data_dir / "product_category_name_translation.csv", "product_category_name")
