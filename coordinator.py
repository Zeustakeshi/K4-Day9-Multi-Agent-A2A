"""Coordinator — lớp orchestrate HẠ TẦNG, KHÔNG phải agent LLM.

Nhiệm vụ: đọc input case, gọi lần lượt 6 agent LLM theo đúng thứ tự pha,
parse output, ghi trace.jsonl và output/EC_XXX.json. Không tính toán, không
so sánh, không áp luật nghiệp vụ nào ở đây.

Thứ tự pha bắt buộc:
  PHA 1: Order & Product Agent
  PHA 2: fan-out Customer / Payment / Delivery Agent (song song)
  PHA 3: Policy Agent (fan-in)
  PHA 4: Verifier Agent
"""

import argparse
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from common.data_loader import DataStore
from common.llm_client import AGENT_MODEL, LLMCallError, call_agent
from common.schema import (
    LIMITS,
    validate_customer_output,
    validate_delivery_output,
    validate_final_output,
    validate_order_product_output,
    validate_payment_output,
    validate_policy_output,
)

# Validate CẤU TRÚC (đủ key, đúng kiểu) output của từng agent — không phải validate
# nghiệp vụ. Dùng để coi 1 output sai schema như 1 lỗi cần retry ở tầng hạ tầng,
# giống hệt cách xử lý lỗi parse JSON đã có sẵn trong common/llm_client.py.
OUTPUT_VALIDATORS = {
    "order_product_agent": validate_order_product_output,
    "customer_agent": validate_customer_output,
    "payment_agent": validate_payment_output,
    "delivery_agent": validate_delivery_output,
    "policy_agent": validate_policy_output,
    "verifier_agent": validate_final_output,
}

ROOT = Path(__file__).parent
PROMPTS_DIR = ROOT / "agents" / "prompts"
INPUT_DIR = Path(os.environ.get("INPUT_DIR", "./input"))
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "./output"))
TRACE_FILE = Path(os.environ.get("TRACE_FILE", "./trace.jsonl"))

AGENT_PROMPT_FILES = {
    "order_product_agent": "order_product_agent.md",
    "customer_agent": "customer_agent.md",
    "payment_agent": "payment_agent.md",
    "delivery_agent": "delivery_agent.md",
    "policy_agent": "policy_agent.md",
    "verifier_agent": "verifier_agent.md",
}


def load_prompts() -> dict[str, str]:
    return {
        key: (PROMPTS_DIR / fname).read_text(encoding="utf-8")
        for key, fname in AGENT_PROMPT_FILES.items()
    }


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_trace(entry: dict) -> None:
    with open(TRACE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def truncate_trace() -> None:
    """Ghi đè trace.jsonl khi bắt đầu 1 lượt chạy mới (đề: không append lịch sử cũ)."""
    TRACE_FILE.write_text("", encoding="utf-8")


def run_agent(
    prompts: dict,
    agent_key: str,
    payload: dict,
    case_id: str,
    phase: int,
    input_from,
    output_handoff_to,
    data_provided: list[str] | None = None,
):
    """Gọi 1 agent LLM, ghi 1 dòng trace, trả về (parsed_output | None, status).

    Ngoài retry cho lỗi API/parse JSON (đã xử lý trong call_agent), còn retry khi
    output đúng JSON nhưng SAI CẤU TRÚC (thiếu key bắt buộc theo common/schema.py) —
    đây vẫn là validate hạ tầng thuần tuý (đủ key, đúng kiểu), không phải nghiệp vụ.
    """
    validator = OUTPUT_VALIDATORS.get(agent_key)
    max_retries = int(os.environ.get("LLM_MAX_RETRIES", 1))
    attempts = max_retries + 1

    result = None
    status = "AGENT_FAILED"
    error = None
    meta = {"duration_ms": None, "prompt_tokens": None, "completion_tokens": None}

    for attempt in range(attempts):
        try:
            result, meta = call_agent(prompts[agent_key], payload, agent_key, max_retries=0)
        except LLMCallError as exc:
            result = None
            error = str(exc)
            continue

        if validator is not None:
            schema_errors = validator(result)
            if schema_errors:
                error = f"schema validation failed: {'; '.join(schema_errors)}"
                result = None
                continue

        status = "OK"
        error = None
        break

    entry = {
        "case_id": case_id,
        "phase": phase,
        "agent": agent_key,
        "timestamp": now_iso(),
        "input_received_from": input_from,
        "output_handoff_to": output_handoff_to,
        "model_used": AGENT_MODEL,
        "status": status,
        "duration_ms": meta.get("duration_ms"),
    }
    if data_provided is not None:
        entry["data_provided"] = data_provided
    if meta.get("prompt_tokens") is not None:
        entry["prompt_tokens"] = meta["prompt_tokens"]
    if meta.get("completion_tokens") is not None:
        entry["completion_tokens"] = meta["completion_tokens"]
    if status == "OK":
        entry["output_summary"] = _summarize(agent_key, result)
    else:
        entry["error"] = error
    write_trace(entry)
    return result, status


def _summarize(agent_key: str, result: dict) -> dict:
    """Tóm tắt output cho trace — chỉ trích vài field chính, không tính toán gì thêm."""
    if agent_key == "order_product_agent":
        return {
            "order_status": result.get("order_status"),
            "item_count": len(result.get("items", [])),
            "seller_count": len(result.get("sellers", [])),
        }
    if agent_key == "customer_agent":
        return {
            "repeat_customer": result.get("repeat_customer"),
            "related_order_count": len(result.get("related_order_ids", [])),
        }
    if agent_key == "payment_agent":
        return {
            "reconciled": result.get("reconciled"),
            "split_payment": result.get("split_payment"),
        }
    if agent_key == "delivery_agent":
        return {
            "delivery_variance_hours": result.get("delivery_variance_hours"),
            "late_handoff_seller_ids": result.get("late_handoff_seller_ids"),
        }
    if agent_key == "policy_agent":
        return {
            "primary_issue": result.get("primary_issue"),
            "secondary_issues": result.get("secondary_issues"),
        }
    if agent_key == "verifier_agent":
        return {
            "case_status": (result.get("case_assessment") or {}).get("case_status"),
        }
    return {}


def build_empty_final(case_id: str, note: str) -> dict:
    """Skeleton output khi pipeline lỗi từ pha sớm — không có dữ liệu nào để suy luận.

    Đây là cấu trúc RỖNG thuần tuý (không tự quyết định giá trị nghiệp vụ nào), chỉ
    đảm bảo đủ file/schema theo yêu cầu vận hành (mục 6 MASTER_BUILD_INSTRUCTION).
    """
    return {
        "case_id": case_id,
        "case_assessment": {
            "primary_issue": None,
            "secondary_issues": [],
            "case_status": None,
            "confidence": 0.0,
        },
        "affected_entities": {"order_ids": [], "item_ids": [], "seller_ids": [], "payment_ids": []},
        "customer_context": {"customer_unique_id": None, "related_order_ids": []},
        "product_context": {"product_ids": [], "category_names": []},
        "delivery_analysis": {
            "delivered_at": None,
            "estimated_delivery_at": None,
            "carrier_handoff_at": None,
            "delivery_variance_hours": None,
            "seller_handoff_analysis": [],
            "late_handoff_seller_ids": [],
        },
        "payment_reconciliation": {
            "currency": "BRL",
            "item_total_brl": None,
            "freight_total_brl": None,
            "expected_total_brl": None,
            "payment_total_brl": None,
            "difference_brl": None,
            "reconciled": None,
            "payment_types": [],
        },
        "root_cause_analysis": {"ranked_causes": [], "responsible_parties": []},
        "evidence_ids": [],
        "financial_resolution": {"currency": "BRL", "recommended_refund_brl": 0.0},
        "resolution_actions": [],
        "_pipeline_flag": note,
    }


EVIDENCE_ID_PATTERN = re.compile(
    r"^(order:[^:]+|item:[^:]+:[^:]+|payment:[^:]+:[^:]+|seller:[^:]+|policy:[^:]+)$"
)


def reshape_policy_output_to_final(case_id: str, order_id: str, dossier: dict, policy_output: dict) -> dict:
    """Ráp JSON schema cuối cùng bằng cách RESHAPE thuần tuý các giá trị đã được Policy
    Agent (LLM) quyết định + dữ liệu đã được các domain agent (LLM) tự tính, theo đúng
    công thức mapping mô tả trong agents/prompts/verifier_agent.md (mục "CÁCH RÁP JSON
    CUỐI CÙNG"). Không tính toán, không so sánh, không quyết định nghiệp vụ nào mới —
    chỉ dùng khi Verifier Agent (LLM) lỗi hẳn sau retry, để đảm bảo vẫn có output đúng
    schema (mục 6 MASTER_BUILD_INSTRUCTION) thay vì bỏ trống hoàn toàn.
    """
    op = dossier.get("order_product") or {}
    customer = dossier.get("customer") or {}
    payment = dossier.get("payment") or {}
    delivery = dossier.get("delivery") or {}

    responsible_parties = policy_output.get("responsible_parties") or []
    seller_ids = [rp["party_id"] for rp in responsible_parties if rp.get("party_type") == "seller"]
    if not seller_ids:
        seller_ids = [s["seller_id"] for s in op.get("sellers", []) if s.get("seller_id")]

    evidence_ids = [
        e for e in (policy_output.get("evidence_ids") or []) if isinstance(e, str) and EVIDENCE_ID_PATTERN.match(e)
    ]

    final = {
        "case_id": case_id,
        "case_assessment": {
            "primary_issue": policy_output.get("primary_issue"),
            "secondary_issues": (policy_output.get("secondary_issues") or [])[:5],
            "case_status": policy_output.get("case_status"),
            "confidence": policy_output.get("confidence"),
        },
        "affected_entities": {
            "order_ids": [order_id][: LIMITS["order_ids"]],
            "item_ids": [f"{order_id}:{it['order_item_id']}" for it in op.get("items", [])][: LIMITS["item_ids"]],
            "seller_ids": seller_ids[: LIMITS["seller_ids"]],
            "payment_ids": [f"{order_id}:{p['payment_sequential']}" for p in payment.get("payments", [])][
                : LIMITS["payment_ids"]
            ],
        },
        "customer_context": {
            "customer_unique_id": customer.get("customer_unique_id"),
            "related_order_ids": (customer.get("related_order_ids") or [])[: LIMITS["related_order_ids"]],
        },
        "product_context": {
            "product_ids": [p["product_id"] for p in op.get("products", [])][: LIMITS["product_ids"]],
            "category_names": (op.get("categories") or [])[: LIMITS["category_names"]],
        },
        "delivery_analysis": {
            "delivered_at": delivery.get("delivered_at"),
            "estimated_delivery_at": delivery.get("estimated_delivery_at"),
            "carrier_handoff_at": delivery.get("carrier_handoff_at"),
            "delivery_variance_hours": delivery.get("delivery_variance_hours"),
            "seller_handoff_analysis": delivery.get("seller_handoff_analysis") or [],
            "late_handoff_seller_ids": delivery.get("late_handoff_seller_ids") or [],
        },
        "payment_reconciliation": {
            "currency": "BRL",
            "item_total_brl": payment.get("item_total_brl"),
            "freight_total_brl": payment.get("freight_total_brl"),
            "expected_total_brl": payment.get("expected_total_brl"),
            "payment_total_brl": payment.get("payment_total_brl"),
            "difference_brl": payment.get("difference_brl"),
            "reconciled": payment.get("reconciled"),
            "payment_types": payment.get("payment_types") or [],
        },
        "root_cause_analysis": {
            "ranked_causes": (policy_output.get("ranked_causes") or [])[: LIMITS["root_causes"]],
            "responsible_parties": responsible_parties[: LIMITS["responsible_parties"]],
        },
        "evidence_ids": evidence_ids[: LIMITS["evidence_ids"]],
        "financial_resolution": {
            "currency": "BRL",
            "recommended_refund_brl": policy_output.get("recommended_refund_brl"),
        },
        "resolution_actions": (policy_output.get("resolution_actions") or [])[: LIMITS["resolution_actions"]],
        "_pipeline_flag": "AGENT_FAILED: verifier_agent — reshape tự động từ Policy Agent output, CẦN REVIEW TAY",
    }
    return final


def write_output(case_id: str, payload: dict) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"{case_id}.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def is_case_done(case_id: str) -> bool:
    """True nếu output/{case_id}.json đã tồn tại và là kết quả THÀNH CÔNG hoàn chỉnh
    (không mang cờ `_pipeline_flag` — cờ này chỉ được set khi 1 pha nào đó lỗi hẳn sau
    retry, xem build_empty_final / reshape_policy_output_to_final ở trên). Dùng cho
    `--resume` để không chạy lại case đã xong, thuần là kiểm tra hạ tầng trên output đã
    ghi, không phải quyết định nghiệp vụ.
    """
    out_path = OUTPUT_DIR / f"{case_id}.json"
    if not out_path.exists():
        return False
    try:
        payload = json.loads(out_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    return "_pipeline_flag" not in payload


def process_case(prompts: dict, store: DataStore, case_input: dict) -> str:
    case_id = case_input["case_id"]
    order_id = case_input["customer_request"]["claimed_order_id"]

    # PHA 1 — Order & Product Agent
    op_payload = store.get_order_product_payload(order_id)
    op_output, op_status = run_agent(
        prompts,
        "order_product_agent",
        op_payload,
        case_id,
        1,
        "coordinator",
        ["customer_agent", "payment_agent", "delivery_agent"],
        data_provided=list(op_payload.keys()),
    )
    if op_status != "OK":
        write_output(case_id, build_empty_final(case_id, "AGENT_FAILED: order_product_agent"))
        return "FAILED_PHASE1"

    # PHA 2 — fan-out Customer / Payment / Delivery (song song)
    customer_payload = store.get_customer_payload(order_id)
    payment_payload = store.get_payment_payload(order_id, op_output.get("items", []))
    delivery_payload = {
        "order_delivered_carrier_date": op_output.get("order_delivered_carrier_date"),
        "order_delivered_customer_date": op_output.get("order_delivered_customer_date"),
        "order_estimated_delivery_date": op_output.get("order_estimated_delivery_date"),
        "items": op_output.get("items", []),
        "sellers": op_output.get("sellers", []),
    }

    with ThreadPoolExecutor(max_workers=3) as pool:
        f_customer = pool.submit(
            run_agent,
            prompts,
            "customer_agent",
            customer_payload,
            case_id,
            2,
            "order_product_agent",
            "policy_agent",
            list(customer_payload.keys()),
        )
        f_payment = pool.submit(
            run_agent,
            prompts,
            "payment_agent",
            payment_payload,
            case_id,
            2,
            "order_product_agent",
            "policy_agent",
            list(payment_payload.keys()),
        )
        f_delivery = pool.submit(
            run_agent,
            prompts,
            "delivery_agent",
            delivery_payload,
            case_id,
            2,
            "order_product_agent",
            "policy_agent",
            list(delivery_payload.keys()),
        )
        customer_output, c_status = f_customer.result()
        payment_output, p_status = f_payment.result()
        delivery_output, d_status = f_delivery.result()

    if c_status != "OK" or p_status != "OK" or d_status != "OK":
        failed = [
            name
            for name, s in [("customer_agent", c_status), ("payment_agent", p_status), ("delivery_agent", d_status)]
            if s != "OK"
        ]
        fallback = build_empty_final(case_id, f"AGENT_FAILED: {', '.join(failed)}")
        fallback["affected_entities"]["order_ids"] = [order_id]
        fallback["affected_entities"]["item_ids"] = [
            f"{order_id}:{it['order_item_id']}" for it in op_output.get("items", [])
        ]
        fallback["product_context"]["product_ids"] = [p["product_id"] for p in op_output.get("products", [])]
        fallback["product_context"]["category_names"] = op_output.get("categories", [])
        write_output(case_id, fallback)
        return "FAILED_PHASE2"

    # PHA 3 — Policy Agent (fan-in)
    dossier = {
        "order_product": op_output,
        "customer": customer_output,
        "payment": payment_output,
        "delivery": delivery_output,
    }
    policy_output, policy_status = run_agent(
        prompts,
        "policy_agent",
        dossier,
        case_id,
        3,
        ["order_product_agent", "customer_agent", "payment_agent", "delivery_agent"],
        "verifier_agent",
        data_provided=["order_product", "customer", "payment", "delivery"],
    )
    if policy_status != "OK":
        fallback = build_empty_final(case_id, "AGENT_FAILED: policy_agent")
        fallback["affected_entities"]["order_ids"] = [order_id]
        write_output(case_id, fallback)
        return "FAILED_PHASE3"

    # PHA 4 — Verifier Agent (nhận lại dữ liệu thô gốc + dossier + policy output)
    verifier_payload = {
        "raw_order_data": op_payload,
        "raw_customer_data": customer_payload,
        "raw_payment_data": payment_payload,
        "investigation_dossier": dossier,
        "policy_agent_output": policy_output,
    }
    verifier_output, verifier_status = run_agent(
        prompts,
        "verifier_agent",
        verifier_payload,
        case_id,
        4,
        "policy_agent",
        "coordinator",
        data_provided=list(verifier_payload.keys()),
    )

    if verifier_status == "OK":
        final = dict(verifier_output)
        final["case_id"] = case_id
        write_output(case_id, final)
        return "OK"

    # Verifier lỗi sau retry: reshape output Policy Agent + dossier thành đúng schema
    # cuối cùng (theo mục 6 MASTER_BUILD_INSTRUCTION) thay vì bỏ trống/sai schema,
    # kèm cờ cảnh báo — case này cần review tay vì thiếu bước kiểm chứng của Verifier.
    fallback_payload = reshape_policy_output_to_final(case_id, order_id, dossier, policy_output)
    write_output(case_id, fallback_payload)
    return "FAILED_PHASE4_FALLBACK_POLICY_OUTPUT"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", help="Chạy 1 case duy nhất, vd EC_001")
    parser.add_argument("--all", action="store_true", help="Chạy toàn bộ case trong input/")
    parser.add_argument("--no-truncate-trace", action="store_true")
    parser.add_argument(
        "--resume",
        action="store_true",
        help=(
            "Bỏ qua case đã có output/{CASE}.json thành công (không có _pipeline_flag). "
            "Chỉ chạy lại case còn thiếu file hoặc từng lỗi. Tự động giữ nguyên trace.jsonl "
            "cũ (append) trừ khi --no-truncate-trace không được set thủ công theo ý khác."
        ),
    )
    args = parser.parse_args()

    # --resume mặc định giữ lại trace.jsonl cũ (append) vì các case bị skip không chạy
    # lại nên không có dòng trace mới cho chúng — truncate sẽ xoá mất lịch sử của chúng.
    if not args.no_truncate_trace and not args.resume:
        truncate_trace()

    prompts = load_prompts()
    store = DataStore()

    if args.case:
        case_files = [INPUT_DIR / f"{args.case}.json"]
    elif args.all:
        case_files = sorted(INPUT_DIR.glob("EC_*.json"))
    else:
        print("Chỉ định --case EC_XXX hoặc --all", file=sys.stderr)
        sys.exit(1)

    # Dừng sớm khi fail liên tiếp quá ngưỡng: dấu hiệu quota/rate-limit provider đã bị
    # chặn cứng (không phải lỗi ngẫu nhiên từng case đơn lẻ) — chạy tiếp chỉ tốn thêm
    # quota vào các request gần như chắc chắn fail. Case chưa kịp chạy được giữ nguyên
    # (không ghi output rỗng đè lên), để lần `--resume` sau chạy tiếp đúng chỗ dừng.
    early_stop_after = int(os.environ.get("COORDINATOR_EARLY_STOP_AFTER", 5))
    consecutive_failures = 0

    results = {}
    for case_file in case_files:
        case_input = json.loads(case_file.read_text(encoding="utf-8"))
        case_id = case_input["case_id"]
        if args.resume and is_case_done(case_id):
            print(f"[{case_id}] skip (already OK)", flush=True)
            results[case_id] = "SKIPPED_ALREADY_OK"
            consecutive_failures = 0
            continue
        print(f"[{case_id}] processing...", flush=True)
        status = process_case(prompts, store, case_input)
        results[case_id] = status
        print(f"[{case_id}] -> {status}", flush=True)

        if status == "OK":
            consecutive_failures = 0
        else:
            consecutive_failures += 1
            if early_stop_after > 0 and consecutive_failures >= early_stop_after:
                print(
                    f"\n[dừng sớm] {consecutive_failures} case fail liên tiếp — có thể "
                    "provider đang bị rate-limit/quota chặn cứng. Dừng lại để tránh tốn "
                    "thêm quota; các case chưa chạy vẫn giữ nguyên, chạy lại "
                    "`--all --resume` sau khi quota hồi phục.",
                    flush=True,
                )
                break

    ok = len([v for v in results.values() if v in ("OK", "SKIPPED_ALREADY_OK")])
    print(f"\nDone: {ok}/{len(results)} OK")
    for case_id, status in results.items():
        if status not in ("OK", "SKIPPED_ALREADY_OK"):
            print(f"  {case_id}: {status}")


if __name__ == "__main__":
    main()
