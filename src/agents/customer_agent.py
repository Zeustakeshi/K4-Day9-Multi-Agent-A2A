"""Customer Agent - resolves customer identity and cross-order history."""

from __future__ import annotations

from llm_client import call_llm

SYSTEM_PROMPT = (
    "Ban la Customer Agent trong he thong dieu tra khieu nai e-commerce. "
    "Nhiem vu: tom tat ngan gon lich su mua hang cua khach de ho tro dieu tra vien. "
    "Chi dua tren du lieu duoc cung cap, khong bia them thong tin."
)


def run(data_store, case: dict, trace_logger=None) -> dict:
    order_id = case["customer_request"]["claimed_order_id"]
    order = data_store.get_order(order_id)
    customer = data_store.get_customer(order["customer_id"]) if order else None

    if customer is None:
        return {"customer_unique_id": None, "related_order_ids": [], "summary": None}

    customer_unique_id = customer["customer_unique_id"]
    related_order_ids = data_store.get_related_order_ids(customer_unique_id, order_id)[:5]

    user_prompt = (
        f"Customer unique id: {customer_unique_id}\n"
        f"So don hang khac cua khach nay: {len(related_order_ids)}\n"
        f"Danh sach order id lien quan: {related_order_ids}\n"
        "Hay tom tat trong 1 cau ngan cho dieu tra vien ve mo hinh mua hang cua khach nay."
    )
    summary = call_llm(
        "customer_agent", SYSTEM_PROMPT, user_prompt, trace_logger, case_id=case["case_id"]
    )

    return {
        "customer_unique_id": customer_unique_id,
        "related_order_ids": related_order_ids,
        "summary": summary,
    }
