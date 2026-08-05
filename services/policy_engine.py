from decimal import Decimal
from shared.constants import ROOT_CAUSES

def apply_policy(f: dict) -> dict:
    status, paid, late, late_sellers = f["order_status"], f["payment_total_brl"] > 0, f["delivery_late"], f["late_handoff_seller_ids"]
    if status == "canceled" and paid: issue, refund, party, action = "canceled_order_paid", f["payment_total_brl"], "OLIST_PLATFORM", "issue_full_refund"
    elif status == "unavailable" and paid: issue, refund, party, action = "unavailable_order_paid", f["payment_total_brl"], "OLIST_PLATFORM", "issue_full_refund"
    elif late and late_sellers: issue, refund, party, action = "late_delivery_seller", f["freight_total_brl"], None, "refund_freight"
    elif late: issue, refund, party, action = "late_delivery_logistics", f["freight_total_brl"], "LOGISTICS_PROVIDER", "refund_freight"
    elif f["payment_row_count"] >= 2 and f["reconciled"] is True: issue, refund, party, action = "valid_split_payment", Decimal("0"), None, "explain_valid_split_payment"
    elif f["delivery_late"] is False and f["reconciled"] is True: issue, refund, party, action = "unsupported_late_claim", Decimal("0"), None, "reject_late_refund"
    else: issue, refund, party, action = "unsupported_late_claim", Decimal("0"), None, "reject_late_refund"
    secondary = []
    if f["item_count"] >= 2: secondary.append("multi_item_order")
    if f["seller_count"] >= 2: secondary.append("multi_seller_order")
    if f["payment_row_count"] >= 2: secondary.append("split_payment")
    if f["related_order_ids"] : secondary.append("repeat_customer")
    if f["category_count"] >= 2: secondary.append("multiple_categories")
    actions = [action]
    if issue == "late_delivery_seller": actions.append("review_seller_handoff")
    elif issue == "late_delivery_logistics": actions.append("review_carrier_delay")
    if refund > 0: actions.append("verify_refund_completion")
    if f["seller_count"] >= 2: actions.append("coordinate_multi_seller_case")
    if f["payment_row_count"] >= 2 and issue != "valid_split_payment": actions.append("verify_payment_allocation")
    causes = [{"cause_code": ROOT_CAUSES[issue], "rank": 1}]
    parties = []
    if party: parties.append({"party_type": "platform" if party == "OLIST_PLATFORM" else "logistics_provider", "party_id": party})
    if issue == "late_delivery_seller": parties += [{"party_type":"seller", "party_id": s} for s in late_sellers[:3]]
    return {"primary_issue": issue, "secondary_issues": secondary, "case_status": "action_required" if refund > 0 else "no_action", "confidence": 1.0, "ranked_causes": causes, "responsible_parties": parties[:3], "refund": refund, "actions": actions[:5]}
