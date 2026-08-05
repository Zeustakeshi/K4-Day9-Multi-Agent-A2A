"""Payment Agent - reconciles payment rows against item + freight totals."""

from __future__ import annotations

from calculations import compute_payment_reconciliation
from llm_client import call_llm

SYSTEM_PROMPT = (
    "Ban la Payment Agent trong he thong dieu tra khieu nai e-commerce. "
    "Nhiem vu: doi chieu tong payment voi tong item + freight va giai thich ket qua. "
    "Chi dua tren so lieu duoc cung cap, khong tu tinh lai hay bia so."
)


def run(data_store, case: dict, items: list[dict], trace_logger=None) -> dict:
    order_id = case["customer_request"]["claimed_order_id"]
    payments = data_store.get_payments(order_id)
    reconciliation = compute_payment_reconciliation(items, payments)

    user_prompt = (
        f"expected_total_brl={reconciliation['expected_total_brl']}, "
        f"payment_total_brl={reconciliation['payment_total_brl']}, "
        f"difference_brl={reconciliation['difference_brl']}, "
        f"reconciled={reconciliation['reconciled']}, "
        f"so payment row={len(payments)}.\n"
        "Hay giai thich trong 1 cau ngan ket qua doi soat nay cho dieu tra vien."
    )
    summary = call_llm(
        "payment_agent", SYSTEM_PROMPT, user_prompt, trace_logger, case_id=case["case_id"]
    )

    return {"payments": payments, "reconciliation": reconciliation, "summary": summary}
