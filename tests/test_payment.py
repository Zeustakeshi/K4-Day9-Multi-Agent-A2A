"""Tests for the Payment Agent's deterministic reconciliation core.

Ground truth below was cross-checked directly against
data/olist_order_payments_dataset.csv and data/olist_order_items_dataset.csv
for the real EC_001-EC_005 claimed_order_ids (item_total_brl/freight_total_brl
are what the Order & Product Agent would hand off). No test here loads the
LLM - PaymentAgent.analyze() never depends on it.
"""
from agents.payment_agent import MAX_PAYMENT_IDS, compute_reconciliation


def test_single_payment_reconciles_ec001():
    r = compute_reconciliation(
        "9b75cdaf2d85857ef023980e15d01546", item_total_brl=220.64, freight_total_brl=16.70, has_items=True
    )
    assert r.payment_total_brl == 237.34
    assert r.expected_total_brl == 237.34
    assert r.difference_brl == 0.0
    assert r.reconciled is True
    assert r.payment_count == 1
    assert r.payment_ids == ["9b75cdaf2d85857ef023980e15d01546:1"]
    assert r.payment_types == ["credit_card"]


def test_two_way_split_payment_reconciles_ec002():
    r = compute_reconciliation(
        "eb09635680fadffb33358e40b05c9029", item_total_brl=194.0, freight_total_brl=18.27, has_items=True
    )
    assert r.payment_total_brl == 212.27
    assert r.payment_count == 2
    assert r.reconciled is True
    assert r.payment_types == ["credit_card", "voucher"]


def test_order_without_items_reports_null_reconciliation():
    # No item rows -> Order & Product Agent hands off has_items=False. Reconciliation
    # fields must be null per the brief; the raw payment total is still reported.
    r = compute_reconciliation(
        "some-order-without-items", item_total_brl=0.0, freight_total_brl=0.0, has_items=False
    )
    assert r.expected_total_brl is None
    assert r.difference_brl is None
    assert r.reconciled is None


def test_missing_order_returns_zeroed_result():
    r = compute_reconciliation("does-not-exist", item_total_brl=10.0, freight_total_brl=1.0, has_items=True)
    assert r.payment_total_brl == 0.0
    assert r.payment_count == 0
    assert r.payment_ids == []
    assert r.payment_types == []


def test_payment_ids_capped_but_total_sums_all_rows():
    # Real order with 29 payment rows (outside the official 50, used only to
    # exercise the cap): total must include all 29, payment_ids only the first 5.
    order_id = "fa65dad1b0e818e3ccc5cb0e39231352"
    r = compute_reconciliation(order_id, item_total_brl=0.0, freight_total_brl=457.99, has_items=True)
    assert r.payment_count == 29
    assert r.payment_total_brl == 457.99
    assert len(r.payment_ids) == MAX_PAYMENT_IDS
    assert r.payment_ids == [f"{order_id}:{i}" for i in range(1, 6)]
