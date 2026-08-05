"""Định nghĩa cấu trúc JSON mong đợi ở output từng agent.

Đây là validate CẤU TRÚC (đủ key, đúng kiểu dữ liệu, enum hợp lệ) — KHÔNG phải
validate đúng/sai nghiệp vụ (đó là việc của Policy Agent / Verifier Agent, cả
hai đều là LLM).
"""

PRIMARY_ISSUES = {
    "canceled_order_paid",
    "unavailable_order_paid",
    "late_delivery_seller",
    "late_delivery_logistics",
    "valid_split_payment",
    "unsupported_late_claim",
}

SECONDARY_ISSUES_ORDER = [
    "multi_item_order",
    "multi_seller_order",
    "split_payment",
    "repeat_customer",
    "multiple_categories",
]

CASE_STATUSES = {"action_required", "no_action"}

RESOLUTION_ACTIONS_ORDER = [
    "review_seller_handoff",
    "review_carrier_delay",
    "verify_refund_completion",
    "coordinate_multi_seller_case",
    "verify_payment_allocation",
]

LIMITS = {
    "order_ids": 5,
    "item_ids": 5,
    "seller_ids": 3,
    "payment_ids": 5,
    "related_order_ids": 5,
    "product_ids": 5,
    "category_names": 5,
    "root_causes": 3,
    "responsible_parties": 3,
    "evidence_ids": 20,
    "resolution_actions": 5,
}


def _require_keys(d: dict, keys: list[str], errors: list[str], where: str):
    for k in keys:
        if k not in d:
            errors.append(f"{where}: thiếu field '{k}'")


def validate_order_product_output(d: dict) -> list[str]:
    errors: list[str] = []
    _require_keys(
        d,
        [
            "order_id",
            "order_status",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "items",
            "sellers",
            "products",
            "categories",
            "multi_item_order",
            "multi_seller_order",
            "multiple_categories",
        ],
        errors,
        "order_product",
    )
    if "items" in d and not isinstance(d["items"], list):
        errors.append("order_product: 'items' phải là list")
    return errors


def validate_customer_output(d: dict) -> list[str]:
    errors: list[str] = []
    _require_keys(d, ["customer_unique_id", "related_order_ids", "repeat_customer"], errors, "customer")
    if "related_order_ids" in d and not isinstance(d["related_order_ids"], list):
        errors.append("customer: 'related_order_ids' phải là list")
    return errors


def validate_payment_output(d: dict) -> list[str]:
    errors: list[str] = []
    _require_keys(
        d,
        [
            "payments",
            "item_total_brl",
            "freight_total_brl",
            "expected_total_brl",
            "payment_total_brl",
            "difference_brl",
            "reconciled",
            "payment_types",
            "split_payment",
        ],
        errors,
        "payment",
    )
    return errors


def validate_delivery_output(d: dict) -> list[str]:
    errors: list[str] = []
    _require_keys(
        d,
        [
            "delivered_at",
            "estimated_delivery_at",
            "carrier_handoff_at",
            "delivery_variance_hours",
            "seller_handoff_analysis",
            "late_handoff_seller_ids",
        ],
        errors,
        "delivery",
    )
    if "seller_handoff_analysis" in d and not isinstance(d["seller_handoff_analysis"], list):
        errors.append("delivery: 'seller_handoff_analysis' phải là list")
    return errors


def validate_policy_output(d: dict) -> list[str]:
    errors: list[str] = []
    _require_keys(
        d,
        [
            "primary_issue",
            "secondary_issues",
            "case_status",
            "confidence",
            "responsible_parties",
            "ranked_causes",
            "recommended_refund_brl",
            "resolution_actions",
            "evidence_ids",
        ],
        errors,
        "policy",
    )
    if "primary_issue" in d and d["primary_issue"] not in PRIMARY_ISSUES:
        errors.append(f"policy: primary_issue không hợp lệ: {d['primary_issue']}")
    if "case_status" in d and d["case_status"] not in CASE_STATUSES:
        errors.append(f"policy: case_status không hợp lệ: {d['case_status']}")
    return errors


FINAL_OUTPUT_TOP_KEYS = [
    "case_assessment",
    "affected_entities",
    "customer_context",
    "product_context",
    "delivery_analysis",
    "payment_reconciliation",
    "root_cause_analysis",
    "evidence_ids",
    "financial_resolution",
    "resolution_actions",
]


def validate_final_output(d: dict) -> list[str]:
    errors: list[str] = []
    _require_keys(d, FINAL_OUTPUT_TOP_KEYS, errors, "final_output")
    return errors
