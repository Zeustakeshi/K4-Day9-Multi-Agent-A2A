"""Tests for delivery analysis (actual delivery vs estimate, seller handoff variance)."""
from services.delivery_analysis import delivered_late, hours_between, parse_timestamp, seller_handoff_analysis


def test_delivered_after_estimate_is_late() -> None:
    assert (
        delivered_late(
            {
                "order_delivered_customer_date": "2018-10-20 12:00:00",
                "order_estimated_delivery_date": "2018-10-18 00:00:00",
            }
        )
        is True
    )


def test_delivered_on_estimate_day_boundary_is_not_late() -> None:
    # Estimate carries a 00:00:00 time; equality must not count as late.
    assert (
        delivered_late(
            {
                "order_delivered_customer_date": "2018-10-18 00:00:00",
                "order_estimated_delivery_date": "2018-10-18 00:00:00",
            }
        )
        is False
    )


def test_delivered_before_estimate_is_not_late() -> None:
    assert (
        delivered_late(
            {
                "order_delivered_customer_date": "2018-10-10 08:30:00",
                "order_estimated_delivery_date": "2018-10-18 00:00:00",
            }
        )
        is False
    )


def test_undelivered_order_returns_none() -> None:
    assert (
        delivered_late(
            {
                "order_delivered_customer_date": "",
                "order_estimated_delivery_date": "2018-10-18 00:00:00",
            }
        )
        is None
    )


def test_hours_between_rounds_to_two_decimals() -> None:
    later = parse_timestamp("2018-03-31 15:23:33")
    earlier = parse_timestamp("2018-03-28 00:00:00")
    assert hours_between(later, earlier) == 87.39


def test_hours_between_missing_timestamp_is_none() -> None:
    assert hours_between(None, parse_timestamp("2018-03-28 00:00:00")) is None


def test_seller_handoff_uses_earliest_limit_per_seller() -> None:
    order = {"order_delivered_carrier_date": "2018-03-15 21:33:51"}
    items = [
        {"seller_id": "s1", "shipping_limit_date": "2018-03-20 00:00:00"},
        {"seller_id": "s1", "shipping_limit_date": "2018-03-15 20:31:15"},
        {"seller_id": "s2", "shipping_limit_date": "2018-03-16 00:00:00"},
    ]
    analysis = seller_handoff_analysis(order, items)
    by_seller = {a["seller_id"]: a for a in analysis}

    assert by_seller["s1"]["shipping_limit_at"] == "2018-03-15 20:31:15"
    assert by_seller["s1"]["late_handoff"] is True
    assert by_seller["s2"]["late_handoff"] is False


def test_seller_handoff_with_no_carrier_date_is_not_late() -> None:
    order = {"order_delivered_carrier_date": ""}
    items = [{"seller_id": "s1", "shipping_limit_date": "2018-03-15 20:31:15"}]
    analysis = seller_handoff_analysis(order, items)
    assert analysis[0]["handoff_variance_hours"] is None
    assert analysis[0]["late_handoff"] is False
