"""Policy Agent - applies EC_POLICY_V2 using the deterministic rule engine,
then uses the LLM to produce a short human-readable rationale for the trace.

The classification itself (primary/secondary issue, responsible party,
refund, root cause, actions) is computed by policy.py so results stay
reproducible across runs - a small LLM is not relied on for arithmetic or
priority-ordering decisions.
"""

from __future__ import annotations

from llm_client import call_llm
from policy import (
    build_actions,
    compute_confidence,
    determine_primary_issue,
    determine_secondary_issues,
)

SYSTEM_PROMPT = (
    "Ban la Policy Agent trong he thong dieu tra khieu nai e-commerce, ap dung EC_POLICY_V2. "
    "Nhiem vu: giai thich ngan gon quyet dinh phan loai da duoc tinh boi rule engine. "
    "Khong tu y doi ket qua da duoc cung cap."
)


def run(
    order: dict,
    items: list[dict],
    payments: list[dict],
    seller_ids: list[str],
    category_names: list[str],
    related_order_ids: list[str],
    delivery: dict,
    reconciliation: dict,
    case: dict,
    trace_logger=None,
) -> dict:
    primary_result = determine_primary_issue(order, items, payments, delivery, reconciliation)
    secondary_issues = determine_secondary_issues(
        items, payments, seller_ids, category_names, related_order_ids
    )
    actions = build_actions(primary_result, secondary_issues)
    confidence = compute_confidence(order, items, payments, delivery)

    user_prompt = (
        f"primary_issue={primary_result['primary_issue']}, "
        f"root_cause={primary_result['root_cause']}, "
        f"responsible_parties={primary_result['responsible_parties']}, "
        f"refund_brl={primary_result['refund_brl']}, "
        f"secondary_issues={secondary_issues}, actions={actions}.\n"
        "Hay giai thich trong 1 cau ngan vi sao case duoc phan loai nhu vay theo EC_POLICY_V2."
    )
    rationale = call_llm(
        "policy_agent", SYSTEM_PROMPT, user_prompt, trace_logger, case_id=case["case_id"]
    )

    return {
        "primary_issue": primary_result["primary_issue"],
        "secondary_issues": secondary_issues,
        "case_status": primary_result["case_status"],
        "confidence": confidence,
        "responsible_parties": primary_result["responsible_parties"],
        "refund_brl": primary_result["refund_brl"],
        "root_cause": primary_result["root_cause"],
        "actions": actions,
        "rationale": rationale,
    }
