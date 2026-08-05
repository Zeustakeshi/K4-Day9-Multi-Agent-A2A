"""Shared repository instances so every agent reads one in-memory copy."""
from __future__ import annotations

from functools import lru_cache

from services.customer_repository import CustomerRepository
from services.item_repository import ItemRepository
from services.order_repository import OrderRepository
from services.product_repository import ProductRepository


@lru_cache(maxsize=1)
def get_order_repository() -> OrderRepository:
    return OrderRepository()


@lru_cache(maxsize=1)
def get_item_repository() -> ItemRepository:
    return ItemRepository()


@lru_cache(maxsize=1)
def get_customer_repository() -> CustomerRepository:
    return CustomerRepository()


@lru_cache(maxsize=1)
def get_product_repository() -> ProductRepository:
    return ProductRepository()
