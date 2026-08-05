"""Verifier Agent - validates IDs, amounts, null-handling, array limits and
schema before the file is written. Validation itself is deterministic
(src/verifier.py); the LLM call produces a short audit note for the trace.
"""

from __future__ import annotations

from llm_client import call_llm
from verifier import validate

SYSTEM_PROMPT = (
    "Ban la Verifier Agent trong he thong dieu tra khieu nai e-commerce. "
    "Nhiem vu: doc ket qua kiem tra schema/limit va tom tat tinh trang cho log. "
    "Khong tu sua du lieu, chi bao cao."
)


def run(
    output: dict,
    items: list[dict],
    payments: list[dict],
    seller_ids: list[str],
    case: dict,
    trace_logger=None,
) -> tuple[bool, list[str]]:
    order_id = case["customer_request"]["claimed_order_id"]
    valid_item_keys = {f"item:{order_id}:{i['order_item_id']}" for i in items}
    valid_payment_keys = {f"payment:{order_id}:{p['payment_sequential']}" for p in payments}

    issues = validate(output, valid_item_keys, valid_payment_keys, set(seller_ids))

    user_prompt = (
        f"So loi phat hien: {len(issues)}. Chi tiet: {issues if issues else 'khong co'}.\n"
        "Hay tom tat trong 1 cau ngan tinh trang xac thuc cua case nay."
    )
    note = call_llm(
        "verifier_agent", SYSTEM_PROMPT, user_prompt, trace_logger, case_id=case["case_id"]
    )
    if trace_logger:
        trace_logger.log(case_id=case["case_id"], agent="verifier_agent", verification_note=note, issues=issues)

    return len(issues) == 0, issues
