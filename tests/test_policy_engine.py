from decimal import Decimal
from services.policy_engine import apply_policy

def facts(**overrides):
    f=dict(order_status="delivered",payment_total_brl=Decimal("100"),delivery_late=False,late_handoff_seller_ids=[],freight_total_brl=Decimal("10"),item_count=1,seller_count=1,payment_row_count=1,reconciled=True,related_order_ids=[],category_count=1)
    f.update(overrides); return f

def test_priority_canceled_over_late_and_split():
    r=apply_policy(facts(order_status="canceled",delivery_late=True,late_handoff_seller_ids=["s"],payment_row_count=2)); assert r["primary_issue"]=="canceled_order_paid" and r["refund"]==100
def test_unavailable_paid(): assert apply_policy(facts(order_status="unavailable"))["primary_issue"]=="unavailable_order_paid"
def test_late_seller_and_logistics():
    assert apply_policy(facts(delivery_late=True,late_handoff_seller_ids=["s"]))["primary_issue"]=="late_delivery_seller"
    assert apply_policy(facts(delivery_late=True))["primary_issue"]=="late_delivery_logistics"
def test_split_payment_and_ordered_secondaries():
    r=apply_policy(facts(payment_row_count=2,item_count=2,seller_count=2,related_order_ids=["other"],category_count=2)); assert r["primary_issue"]=="valid_split_payment"; assert r["secondary_issues"]==["multi_item_order","multi_seller_order","split_payment","repeat_customer","multiple_categories"]; assert "verify_payment_allocation" not in r["actions"]
def test_payment_mismatch_does_not_become_valid_split():
    assert apply_policy(facts(payment_row_count=2,reconciled=False))["primary_issue"]=="unsupported_late_claim"
