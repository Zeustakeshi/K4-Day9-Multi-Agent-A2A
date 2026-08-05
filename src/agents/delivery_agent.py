"""Delivery Agent - computes delivery variance and seller handoff variance."""

from __future__ import annotations

from calculations import compute_delivery_analysis
from llm_client import call_llm

SYSTEM_PROMPT = (
    "Ban la Delivery Agent trong he thong dieu tra khieu nai e-commerce. "
    "Nhiem vu: phan tich thoi gian giao hang va thoi diem seller ban giao carrier. "
    "Chi dua tren so lieu duoc cung cap, khong tu suy dien su kien khong co trong du lieu."
)


def run(order: dict, items: list[dict], case: dict, trace_logger=None) -> dict:
    delivery = compute_delivery_analysis(order, items)

    user_prompt = (
        f"delivery_variance_hours={delivery['delivery_variance_hours']}, "
        f"is_late_delivery={delivery['is_late_delivery']}, "
        f"late_handoff_seller_ids={delivery['late_handoff_seller_ids']}.\n"
        "Hay giai thich trong 1 cau ngan nguyen nhan giao hang (dung han/tre, do seller hay logistics)."
    )
    summary = call_llm(
        "delivery_agent", SYSTEM_PROMPT, user_prompt, trace_logger, case_id=case["case_id"]
    )

    delivery["summary"] = summary
    return delivery
