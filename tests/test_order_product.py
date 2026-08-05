import csv
from pathlib import Path

from agents.order_product_agent import OrderProductAgent
from services.item_repository import ItemRepository
from services.order_repository import OrderRepository
from services.product_repository import ProductRepository


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _agent(tmp_path: Path) -> OrderProductAgent:
    orders = tmp_path / "orders.csv"
    items = tmp_path / "items.csv"
    sellers = tmp_path / "sellers.csv"
    products = tmp_path / "products.csv"
    _write_csv(
        orders,
        ["order_id", "order_status"],
        [
            {"order_id": "order-1", "order_status": "delivered"},
            {"order_id": "empty-order", "order_status": "canceled"},
            {"order_id": "many-order", "order_status": "shipped"},
        ],
    )
    item_rows = [
        {
            "order_id": "order-1",
            "order_item_id": "1",
            "product_id": "p1",
            "seller_id": "seller-a",
            "shipping_limit_date": "2018-02-01 10:00:00",
            "price": "10.005",
            "freight_value": "2.335",
        },
        {
            "order_id": "order-1",
            "order_item_id": "2",
            "product_id": "p2",
            "seller_id": "seller-b",
            "shipping_limit_date": "2018-02-03 10:00:00",
            "price": "20.005",
            "freight_value": "3.335",
        },
    ]
    item_rows.extend(
        {
            "order_id": "many-order",
            "order_item_id": str(index),
            "product_id": f"p{index}",
            "seller_id": f"seller-{index}",
            "shipping_limit_date": "2018-01-01 10:00:00",
            "price": "1.00",
            "freight_value": "0.10",
        }
        for index in range(1, 8)
    )
    _write_csv(
        items,
        ["order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date", "price", "freight_value"],
        item_rows,
    )
    _write_csv(
        sellers,
        ["seller_id", "seller_city"],
        [
            {"seller_id": "seller-a", "seller_city": "a"},
            {"seller_id": "seller-b", "seller_city": "b"},
            *[{"seller_id": f"seller-{index}", "seller_city": "c"} for index in range(1, 8)],
        ],
    )
    _write_csv(
        products,
        ["product_id", "product_category_name"],
        [
            {"product_id": "p1", "product_category_name": "beleza_saude"},
            {"product_id": "p2", "product_category_name": "esporte_lazer"},
            *[{"product_id": f"p{index}", "product_category_name": "cat"} for index in range(3, 8)],
        ],
    )
    return OrderProductAgent(OrderRepository(orders), ItemRepository(items, sellers), ProductRepository(products))


def test_returns_status_entities_totals_products_and_categories(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("order-1")

    assert result["order_found"] is True
    assert result["order_status"] == "delivered"
    assert result["item_ids"] == ["order-1:1", "order-1:2"]
    assert result["seller_ids"] == ["seller-a", "seller-b"]
    assert result["item_total_brl"] == 30.01
    assert result["freight_total_brl"] == 5.67
    assert result["item_count"] == 2
    assert result["product_ids"] == ["p1", "p2"]
    assert result["category_names"] == ["beleza_saude", "esporte_lazer"]
    assert result["category_count"] == 2


def test_missing_order(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("does-not-exist")
    assert result["order_found"] is False
    assert result["item_ids"] == []
    assert result["product_ids"] == []
    assert result["category_names"] == []


def test_order_without_items_has_zero_totals(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("empty-order")
    assert result["order_status"] == "canceled"
    assert result["item_ids"] == []
    assert result["seller_ids"] == []
    assert result["item_total_brl"] == 0.0
    assert result["freight_total_brl"] == 0.0
    assert result["item_count"] == 0


def test_entity_lists_are_capped_but_counts_use_every_item(tmp_path: Path) -> None:
    result = _agent(tmp_path).analyze("many-order")
    assert len(result["item_ids"]) == 5
    assert len(result["seller_ids"]) == 3
    assert result["item_count"] == 7
    assert len(result["all_seller_ids"]) == 7
    assert len(result["product_ids"]) == 5
    assert result["item_total_brl"] == 7.0
    assert result["freight_total_brl"] == 0.7
