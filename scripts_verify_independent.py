"""Independent cross-check: recompute delivery/payment/policy numbers directly
with pandas (no reuse of src/ code) and diff against output/EC_*.json.

This is a one-off verification script, not part of the pipeline.
"""

import glob
import json
import os
from datetime import datetime

import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")

orders = pd.read_csv(os.path.join(DATA_DIR, "olist_orders_dataset.csv"))
items = pd.read_csv(os.path.join(DATA_DIR, "olist_order_items_dataset.csv"))
payments = pd.read_csv(os.path.join(DATA_DIR, "olist_order_payments_dataset.csv"))

FMT = "%Y-%m-%d %H:%M:%S"


def parse(v):
    if pd.isna(v):
        return None
    return datetime.strptime(str(v), FMT)


mismatches = 0
checked = 0

for fp in sorted(glob.glob(os.path.join(ROOT, "output", "EC_*.json"))):
    out = json.load(open(fp, encoding="utf-8"))
    order_id = out["affected_entities"]["order_ids"][0]

    order_row = orders[orders["order_id"] == order_id].iloc[0]
    item_rows = items[items["order_id"] == order_id]
    pay_rows = payments[payments["order_id"] == order_id]

    delivered = parse(order_row["order_delivered_customer_date"])
    estimated = parse(order_row["order_estimated_delivery_date"])
    carrier = parse(order_row["order_delivered_carrier_date"])

    expected_variance = None
    if delivered and estimated:
        expected_variance = round((delivered - estimated).total_seconds() / 3600, 2)

    got_variance = out["delivery_analysis"]["delivery_variance_hours"]

    if expected_variance != got_variance:
        print(f"{out['case_id']}: delivery_variance mismatch expected={expected_variance} got={got_variance}")
        mismatches += 1

    # payment reconciliation
    if not item_rows.empty:
        item_total = round(item_rows["price"].sum(), 2)
        freight_total = round(item_rows["freight_value"].sum(), 2)
        expected_total = round(item_total + freight_total, 2)
        payment_total = round(pay_rows["payment_value"].sum(), 2)
        diff = round(payment_total - expected_total, 2)
        reconciled = abs(diff) <= 0.10

        pr = out["payment_reconciliation"]
        if pr["expected_total_brl"] != expected_total or pr["payment_total_brl"] != payment_total or pr["reconciled"] != reconciled:
            print(
                f"{out['case_id']}: payment mismatch expected(total={expected_total},pay={payment_total},rec={reconciled}) "
                f"got(total={pr['expected_total_brl']},pay={pr['payment_total_brl']},rec={pr['reconciled']})"
            )
            mismatches += 1

    # order_status based primary issue sanity
    status = order_row["order_status"]
    pay_sum = pay_rows["payment_value"].sum()
    primary = out["case_assessment"]["primary_issue"]

    if status == "canceled" and pay_sum > 0 and primary != "canceled_order_paid":
        print(f"{out['case_id']}: expected canceled_order_paid, got {primary}")
        mismatches += 1
    if status == "unavailable" and pay_sum > 0 and primary != "unavailable_order_paid":
        print(f"{out['case_id']}: expected unavailable_order_paid, got {primary}")
        mismatches += 1

    checked += 1

print(f"\nChecked {checked} cases, {mismatches} mismatches found.")
