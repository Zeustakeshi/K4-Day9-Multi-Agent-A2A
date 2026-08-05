"""Offline checks for the 50 input cases and decision-neutral facts."""

from pathlib import Path

import pytest

from ecommerce_a2a.data_repository import OlistRepository


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def repository() -> OlistRepository:
    return OlistRepository(PROJECT_ROOT / "data")


@pytest.fixture(scope="module")
def cases(repository: OlistRepository):
    return repository.load_cases(PROJECT_ROOT / "input")


@pytest.fixture(scope="module")
def facts(repository: OlistRepository, cases):
    return tuple(map(repository.build_case_facts, cases))


def test_exact_input_batch(cases) -> None:
    assert len(cases) == 50
    assert cases[0].case_id == "EC_001"
    assert cases[-1].case_id == "EC_050"
    assert len(set(map(lambda item: item.case_id, cases))) == 50


def test_every_claimed_order_resolves(facts) -> None:
    assert len(facts) == 50
    assert all(
        map(
            lambda item: item.order.order_id
            == item.case_input.customer_request.claimed_order_id,
            facts,
        )
    )
    assert all(map(lambda item: item.payment.payment_row_count > 0, facts))


def test_fact_limits_match_output_contract(facts) -> None:
    assert max(map(lambda item: item.order_product.item_row_count, facts)) <= 5
    assert max(map(lambda item: item.order_product.seller_count, facts)) <= 3
    assert max(map(lambda item: item.payment.payment_row_count, facts)) <= 5
    assert max(map(lambda item: item.customer.related_order_count, facts)) <= 5


def test_empty_item_null_handling(facts) -> None:
    empty_item_fact = next(
        filter(lambda item: item.order_product.item_row_count == 0, facts)
    )
    assert empty_item_fact.order_product.item_total_brl == 0
    assert empty_item_fact.order_product.freight_total_brl == 0
    assert empty_item_fact.order_product.expected_total_brl is None
    assert empty_item_fact.payment.difference_brl is None
    assert empty_item_fact.order_product.items == []
    assert empty_item_fact.delivery.seller_handoffs == []


def test_money_facts_are_reproducible(facts) -> None:
    item_cases = tuple(
        filter(lambda item: item.order_product.expected_total_brl is not None, facts)
    )
    assert all(
        map(
            lambda item: round(
                item.payment.payment_total_brl
                - item.order_product.expected_total_brl,
                2,
            )
            == item.payment.difference_brl,
            item_cases,
        )
    )

