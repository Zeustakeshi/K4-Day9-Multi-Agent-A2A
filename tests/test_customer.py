import csv
from pathlib import Path

from agents.customer_agent import CustomerAgent
from services.customer_repository import CustomerRepository
from services.order_repository import OrderRepository


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _agent(tmp_path: Path) -> CustomerAgent:
    customers = tmp_path / "customers.csv"
    orders = tmp_path / "orders.csv"
    _write_csv(
        customers,
        ["customer_id", "customer_unique_id"],
        [
            {"customer_id": "cust-1", "customer_unique_id": "unique-A"},
            {"customer_id": "cust-2", "customer_unique_id": "unique-A"},
            {"customer_id": "cust-3", "customer_unique_id": "unique-B"},
        ],
    )
    _write_csv(
        orders,
        ["order_id", "customer_id", "order_purchase_timestamp"],
        [
            {"order_id": "order-1", "customer_id": "cust-1", "order_purchase_timestamp": "2018-01-01 10:00:00"},
            {"order_id": "order-2", "customer_id": "cust-2", "order_purchase_timestamp": "2018-02-01 10:00:00"},
            {"order_id": "order-3", "customer_id": "cust-3", "order_purchase_timestamp": "2018-03-01 10:00:00"},
        ],
    )
    return CustomerAgent(CustomerRepository(customers, orders), OrderRepository(orders))


def test_repeat_customer_reports_related_orders_oldest_first(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("order-2")
    assert result["customer_unique_id"] == "unique-A"
    assert result["related_order_ids"] == ["order-1"]
    assert result["has_repeat_customer"] is True


def test_first_time_customer_has_no_related_orders(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("order-3")
    assert result["customer_unique_id"] == "unique-B"
    assert result["related_order_ids"] == []
    assert result["has_repeat_customer"] is False


def test_missing_order_returns_empty_context(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("does-not-exist")
    assert result["customer_unique_id"] is None
    assert result["related_order_ids"] == []
    assert result["has_repeat_customer"] is False
