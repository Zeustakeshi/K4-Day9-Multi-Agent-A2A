from decimal import Decimal, ROUND_HALF_UP
from shared.constants import TOLERANCE_BRL


def money(value):
    if value is None:
        return None
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def decide(facts):
    status = facts["order_status"]
    payment = facts["payment_total_brl"] or 0
    delivered_late = facts["delivery_late"] is True
    late_sellers = facts["late_handoff_seller_ids"]
    reconciled = facts["reconciled"]
    freight = facts["freight_total_brl"] or 0
    if status == "canceled" and payment > 0:
        primary, refund, action, cause, parties = "canceled_order_paid", payment, "issue_full_refund", "ORDER_CANCELED_AFTER_PAYMENT", [{"party_type": "platform", "party_id": "OLIST_PLATFORM"}]
    elif status == "unavailable" and payment > 0:
        primary, refund, action, cause, parties = "unavailable_order_paid", payment, "issue_full_refund", "ORDER_UNAVAILABLE_AFTER_PAYMENT", [{"party_type": "platform", "party_id": "OLIST_PLATFORM"}]
    elif delivered_late and late_sellers:
        primary, refund, action, cause, parties = "late_delivery_seller", freight, "refund_freight", "SELLER_HANDOFF_AFTER_LIMIT", [{"party_type": "seller", "party_id": x} for x in late_sellers]
    elif delivered_late:
        primary, refund, action, cause, parties = "late_delivery_logistics", freight, "refund_freight", "CARRIER_DELIVERED_AFTER_ESTIMATE", [{"party_type": "logistics_provider", "party_id": "LOGISTICS_PROVIDER"}]
    elif len(facts["payments"]) >= 2 and reconciled:
        primary, refund, action, cause, parties = "valid_split_payment", 0, "explain_valid_split_payment", "MULTIPLE_PAYMENTS_RECONCILED", []
    else:
        primary, refund, action, cause, parties = "unsupported_late_claim", 0, "reject_late_refund", "DELIVERY_WITHIN_ESTIMATE", []
    secondary = []
    if len(facts["items"]) >= 2: secondary.append("multi_item_order")
    if len(set(x["seller_id"] for x in facts["items"])) >= 2: secondary.append("multi_seller_order")
    if len(facts["payments"]) >= 2: secondary.append("split_payment")
    if facts["repeat_customer"]: secondary.append("repeat_customer")
    if len(facts["category_names"]) >= 2: secondary.append("multiple_categories")
    actions = [action]
    if primary == "late_delivery_seller": actions.append("review_seller_handoff")
    if primary == "late_delivery_logistics": actions.append("review_carrier_delay")
    if refund > 0: actions.append("verify_refund_completion")
    if len(set(x["seller_id"] for x in facts["items"])) >= 2: actions.append("coordinate_multi_seller_case")
    if len(facts["payments"]) >= 2 and primary != "valid_split_payment": actions.append("verify_payment_allocation")
    return {"primary_issue": primary, "secondary_issues": secondary, "refund": money(refund), "action": action, "cause": cause, "parties": parties, "actions": actions[:5], "case_status": "action_required" if refund > 0 else "no_action"}
