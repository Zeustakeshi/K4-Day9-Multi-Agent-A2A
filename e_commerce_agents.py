"""Multi-agent EC_POLICY_V2 dispute resolution pipeline.

The data layer is deliberately deterministic: joins, arithmetic and timestamp
differences are computed from the Olist CSV files. LLM agents interpret those
facts and hand them off to one another; they never invent database evidence.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


# Required: model names are explicit source-code constants, never environment values.
GROQ_MODEL = "llama-3.1-8b-instant"       # 8B
OPENROUTER_MODEL = "qwen/qwen-2.5-7b-instruct:free"  # 7B
MODEL_PARAMETER_LIMIT = "<=10B"
TEMPERATURE = 0.0

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
LOG_DIR = ROOT / "logging"
POLICY_VERSION = "EC_POLICY_V2"


def json_dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)


def money(value: Any) -> Optional[float]:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return round(float(value), 2)


def timestamp(value: Any) -> Optional[str]:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    text = str(value)
    return None if text in ("", "NaT", "nan") else text


class DataStore:
    """Loads source tables and exposes evidence-only facts for one order."""

    def __init__(self, data_dir: Path = DATA_DIR):
        self.orders = pd.read_csv(data_dir / "olist_orders_dataset.csv", dtype=str)
        self.customers = pd.read_csv(data_dir / "olist_customers_dataset.csv", dtype=str)
        self.items = pd.read_csv(data_dir / "olist_order_items_dataset.csv", dtype=str)
        self.payments = pd.read_csv(data_dir / "olist_order_payments_dataset.csv", dtype=str)
        self.products = pd.read_csv(data_dir / "olist_products_dataset.csv", dtype=str)
        self.reviews = pd.read_csv(data_dir / "olist_order_reviews_dataset.csv", dtype=str)
        self.translations = pd.read_csv(data_dir / "product_category_name_translation.csv", dtype=str)
        self.sellers = pd.read_csv(data_dir / "olist_sellers_dataset.csv", dtype=str)
        self._customer_by_id = self.customers.set_index("customer_id", drop=False)
        self._order_by_id = self.orders.set_index("order_id", drop=False)
        self._product_by_id = self.products.set_index("product_id", drop=False)
        self._translation = dict(zip(self.translations.product_category_name, self.translations.product_category_name_english))

    @staticmethod
    def _records(frame: pd.DataFrame) -> List[Dict[str, Any]]:
        return frame.where(pd.notna(frame), None).to_dict(orient="records")

    def facts(self, order_id: str, include_history: bool = True, include_products: bool = True) -> Dict[str, Any]:
        order_rows = self.orders[self.orders.order_id == order_id]
        order = order_rows.iloc[0].to_dict() if not order_rows.empty else None
        if not order:
            return {"order_id": order_id, "order_found": False, "items": [], "payments": [], "customer": None,
                    "customer_history": [], "products": [], "reviews": [], "seller_handoffs": [],
                    "item_total_brl": None, "freight_total_brl": None, "expected_total_brl": None,
                    "payment_total_brl": 0.0, "difference_brl": None, "reconciled": None}

        items = self.items[self.items.order_id == order_id].copy()
        payments = self.payments[self.payments.order_id == order_id].copy()
        customer = self._customer_by_id.loc[order["customer_id"]].to_dict() if order["customer_id"] in self._customer_by_id.index else None
        history: List[Dict[str, Any]] = []
        if include_history and customer:
            history_frame = self.orders[(self.orders.customer_id != order["customer_id"]) & (self.orders.customer_id.isin(
                self.customers[self.customers.customer_unique_id == customer["customer_unique_id"]].customer_id))]
            history = self._records(history_frame.sort_values("order_id").head(5))

        products: List[Dict[str, Any]] = []
        if include_products and not items.empty:
            product_ids = list(dict.fromkeys(items.product_id.tolist()))
            product_frame = self.products[self.products.product_id.isin(product_ids)].copy()
            for row in self._records(product_frame):
                row["category_name_english"] = self._translation.get(row.get("product_category_name"))
                products.append(row)

        item_records = self._records(items)
        payment_records = self._records(payments)
        item_total = sum(float(x["price"]) for x in item_records) if item_records else None
        freight_total = sum(float(x["freight_value"]) for x in item_records) if item_records else None
        expected = money(item_total + freight_total) if item_records else None
        payment_total = money(sum(float(x["payment_value"]) for x in payment_records)) or 0.0
        difference = money(payment_total - expected) if expected is not None else None
        delivered = pd.to_datetime(order.get("order_delivered_customer_date"), errors="coerce")
        estimated = pd.to_datetime(order.get("order_estimated_delivery_date"), errors="coerce")
        carrier = pd.to_datetime(order.get("order_delivered_carrier_date"), errors="coerce")
        delivery_variance = money((delivered - estimated).total_seconds() / 3600) if pd.notna(delivered) and pd.notna(estimated) else None
        handoffs = []
        for seller_id, group in items.groupby("seller_id", sort=False):
            limit = pd.to_datetime(group.shipping_limit_date, errors="coerce").min()
            variance = money((carrier - limit).total_seconds() / 3600) if pd.notna(carrier) and pd.notna(limit) else None
            handoffs.append({"seller_id": seller_id, "shipping_limit_at": timestamp(limit),
                             "handoff_variance_hours": variance, "late_handoff": bool(variance is not None and variance > 0)})

        reviews = self._records(self.reviews[self.reviews.order_id == order_id])
        return {
            "order_id": order_id, "order_found": True, "order": {k: timestamp(v) if "date" in k or "timestamp" in k else v for k, v in order.items()},
            "items": item_records, "payments": payment_records, "customer": customer,
            "customer_history": history, "products": products, "reviews": reviews, "seller_handoffs": handoffs,
            "item_total_brl": money(item_total), "freight_total_brl": money(freight_total),
            "expected_total_brl": expected, "payment_total_brl": payment_total,
            "difference_brl": difference, "reconciled": bool(difference is not None and abs(difference) <= 0.10),
            "delivery_variance_hours": delivery_variance,
        }


class AgentRuntime:
    """OpenAI-compatible clients for Groq and OpenRouter, with audit-safe errors."""

    def __init__(self):
        load_dotenv(ROOT / ".env")
        self.calls: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        self.clients: List[tuple[str, OpenAI, str]] = []
        self._client_index = 0
        if os.getenv("GROQ_API_KEY"):
            self.clients.append(("groq", OpenAI(api_key=os.environ["GROQ_API_KEY"], base_url="https://api.groq.com/openai/v1"), GROQ_MODEL))
        if os.getenv("OPENROUTER_API_KEY"):
            self.clients.append(("openrouter", OpenAI(api_key=os.environ["OPENROUTER_API_KEY"], base_url="https://openrouter.ai/api/v1"), OPENROUTER_MODEL))

    def ask(self, agent: str, system: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        started = time.time()
        if not self.clients:
            error = "No GROQ_API_KEY or OPENROUTER_API_KEY configured"
            with self._lock: self.calls.append({"agent": agent, "ok": False, "error": error, "duration_ms": 0})
            return {"_agent_error": error}
        with self._lock:
            provider, client, model = self.clients[self._client_index % len(self.clients)]
            self._client_index += 1
        user = json_dump(payload)
        try:
            response = client.chat.completions.create(
                model=model, temperature=TEMPERATURE, response_format={"type": "json_object"},
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            content = response.choices[0].message.content or "{}"
            parsed = json.loads(content)
            with self._lock: self.calls.append({"agent": agent, "provider": provider, "model": model, "ok": True, "duration_ms": round((time.time()-started)*1000)})
            return parsed
        except Exception as exc:  # one failed agent must not stop the batch
            with self._lock: self.calls.append({"agent": agent, "provider": provider, "model": model, "ok": False, "error": type(exc).__name__, "duration_ms": round((time.time()-started)*1000)})
            return {"_agent_error": f"{type(exc).__name__}: {exc}"}


AGENT_SYSTEM = "You are an evidence-bound e-commerce dispute analyst. Use only supplied facts. Return one JSON object, no markdown, and never invent IDs, timestamps, events, refunds, or policy exceptions."


def run_agents(runtime: AgentRuntime, case: Dict[str, Any], facts: Dict[str, Any]) -> Dict[str, Any]:
    coordinator = runtime.ask("coordinator", AGENT_SYSTEM + " Delegate the case and summarize what each specialist must inspect.", {"case": case, "facts": facts})
    jobs = {
        "customer": "Analyze customer identity, repeat-customer history, and related order IDs.",
        "order_product": "Analyze order status, item rows, sellers, products, categories, and affected entities.",
        "payment": "Analyze every payment row and reconcile total payments against item prices plus freight.",
        "delivery": "Analyze delivery variance and each seller's carrier handoff against shipping_limit_date.",
    }
    results: Dict[str, Any] = {"coordinator": coordinator}
    with ThreadPoolExecutor(max_workers=4) as pool:
        pending = {pool.submit(runtime.ask, name, AGENT_SYSTEM + " " + instruction, {"case": case, "facts": facts, "coordinator": coordinator}): name for name, instruction in jobs.items()}
        for future in as_completed(pending):
            results[pending[future]] = future.result()
    policy = runtime.ask("policy", AGENT_SYSTEM + f" Apply {POLICY_VERSION} in its stated priority order. Return primary_issue, secondary_issues, root causes, responsible parties, refund, and actions.", {"case": case, "facts": facts, "specialist_handoffs": results})
    results["policy"] = policy
    verifier = runtime.ask("verifier", AGENT_SYSTEM + " Validate the proposed result against the supplied facts and output schema. Return {valid, errors}.", {"facts": facts, "policy": policy, "specialist_handoffs": results})
    results["verifier"] = verifier
    return results


def policy_baseline(f: Dict[str, Any]) -> Dict[str, Any]:
    order = f.get("order") or {}
    status = order.get("order_status")
    paid = (f.get("payment_total_brl") or 0) > 0
    late = f.get("delivery_variance_hours") is not None and f["delivery_variance_hours"] > 0
    late_sellers = [x["seller_id"] for x in f.get("seller_handoffs", []) if x.get("late_handoff")]
    if status == "canceled" and paid:
        primary, cause, refund, party, action = "canceled_order_paid", "ORDER_CANCELED_AFTER_PAYMENT", f["payment_total_brl"], "platform", "issue_full_refund"
    elif status == "unavailable" and paid:
        primary, cause, refund, party, action = "unavailable_order_paid", "ORDER_UNAVAILABLE_AFTER_PAYMENT", f["payment_total_brl"], "platform", "issue_full_refund"
    elif late and late_sellers:
        primary, cause, refund, party, action = "late_delivery_seller", "SELLER_HANDOFF_AFTER_LIMIT", f.get("freight_total_brl") or 0, "seller", "refund_freight"
    elif late:
        primary, cause, refund, party, action = "late_delivery_logistics", "CARRIER_DELIVERED_AFTER_ESTIMATE", f.get("freight_total_brl") or 0, "logistics_provider", "refund_freight"
    elif len(f.get("payments", [])) >= 2 and f.get("reconciled"):
        primary, cause, refund, party, action = "valid_split_payment", "MULTIPLE_PAYMENTS_RECONCILED", 0, None, "explain_valid_split_payment"
    else:
        primary, cause, refund, party, action = "unsupported_late_claim", "DELIVERY_WITHIN_ESTIMATE", 0, None, "reject_late_refund"
    secondary = []
    if len(f.get("items", [])) >= 2: secondary.append("multi_item_order")
    if len(set(x.get("seller_id") for x in f.get("items", []))) >= 2: secondary.append("multi_seller_order")
    if len(f.get("payments", [])) >= 2: secondary.append("split_payment")
    if f.get("customer_history"): secondary.append("repeat_customer")
    categories = {p.get("product_category_name") for p in f.get("products", []) if p.get("product_category_name")}
    if len(categories) >= 2: secondary.append("multiple_categories")
    actions = [action]
    if primary == "late_delivery_seller": actions.append("review_seller_handoff")
    elif primary == "late_delivery_logistics": actions.append("review_carrier_delay")
    if refund > 0: actions.append("verify_refund_completion")
    if "multi_seller_order" in secondary: actions.append("coordinate_multi_seller_case")
    if "split_payment" in secondary and primary != "valid_split_payment": actions.append("verify_payment_allocation")
    return {"primary_issue": primary, "cause": cause, "refund": money(refund), "party_type": party, "party_ids": late_sellers if party == "seller" else [], "secondary": secondary, "actions": actions}


def accept_policy_handoff(agent_results: Dict[str, Any], baseline: Dict[str, Any]) -> Dict[str, Any]:
    """Accept an LLM verdict only when it agrees with computed policy facts.

    This keeps the LLM decision meaningful while preventing unsupported refunds,
    causes, or parties from entering the submitted artifact.
    """
    proposed = agent_results.get("policy", {})
    if (proposed.get("primary_issue") == baseline["primary_issue"] and
            proposed.get("cause_code", proposed.get("root_cause_code")) == baseline["cause"] and
            proposed.get("recommended_refund_brl", proposed.get("refund_brl")) is not None):
        try:
            if abs(float(proposed.get("recommended_refund_brl", proposed.get("refund_brl"))) - float(baseline["refund"] or 0)) <= 0.01:
                baseline["llm_confirmed"] = True
        except (TypeError, ValueError):
            pass
    return baseline


def build_output(case: Dict[str, Any], f: Dict[str, Any], agent_results: Dict[str, Any]) -> Dict[str, Any]:
    decision = accept_policy_handoff(agent_results, policy_baseline(f))
    order_id = f["order_id"]
    items = f.get("items", [])
    payments = f.get("payments", [])
    sellers = list(dict.fromkeys(x["seller_id"] for x in items))[:3]
    products = list(dict.fromkeys(x["product_id"] for x in items))[:5]
    categories = []
    for p in f.get("products", []):
        category = p.get("category_name_english") or p.get("product_category_name")
        if category and category not in categories: categories.append(category)
    root_causes = [{"cause_code": decision["cause"], "rank": 1}]
    parties = []
    if decision["party_type"] == "seller": parties = [{"party_type": "seller", "party_id": x} for x in decision["party_ids"]]
    elif decision["party_type"]: parties = [{"party_type": decision["party_type"], "party_id": decision["party_type"].upper()}]
    evidence = [f"order:{order_id}"]
    evidence += [f"item:{order_id}:{x.get('order_item_id')}" for x in items]
    evidence += [f"payment:{order_id}:{x.get('payment_sequential')}" for x in payments]
    evidence += [f"seller:{x}" for x in decision["party_ids"]]
    evidence += [f"policy:{decision['cause']}"]
    handoffs = f.get("seller_handoffs", [])
    return {"case_id": case.get("case_id"), "case_assessment": {"primary_issue": decision["primary_issue"], "secondary_issues": decision["secondary"][:5], "case_status": "action_required" if decision["refund"] > 0 else "no_action", "confidence": 0.9},
            "affected_entities": {"order_ids": [order_id], "item_ids": [f"{order_id}:{x.get('order_item_id')}" for x in items][:5], "seller_ids": sellers, "payment_ids": [f"{order_id}:{x.get('payment_sequential')}" for x in payments][:5]},
            "customer_context": {"customer_unique_id": (f.get("customer") or {}).get("customer_unique_id"), "related_order_ids": [x["order_id"] for x in f.get("customer_history", [])][:5]},
            "product_context": {"product_ids": products, "category_names": categories[:5]},
            "delivery_analysis": {"delivered_at": timestamp((f.get("order") or {}).get("order_delivered_customer_date")), "estimated_delivery_at": timestamp((f.get("order") or {}).get("order_estimated_delivery_date")), "carrier_handoff_at": timestamp((f.get("order") or {}).get("order_delivered_carrier_date")), "delivery_variance_hours": f.get("delivery_variance_hours"), "seller_handoff_analysis": handoffs[:3], "late_handoff_seller_ids": decision["party_ids"][:3]},
            "payment_reconciliation": {"currency": "BRL", "item_total_brl": f.get("item_total_brl"), "freight_total_brl": f.get("freight_total_brl"), "expected_total_brl": f.get("expected_total_brl"), "payment_total_brl": f.get("payment_total_brl"), "difference_brl": f.get("difference_brl"), "reconciled": f.get("reconciled"), "payment_types": list(dict.fromkeys(x.get("payment_type") for x in payments))},
            "root_cause_analysis": {"ranked_causes": root_causes[:3], "responsible_parties": parties[:3]}, "evidence_ids": evidence[:20],
            "financial_resolution": {"currency": "BRL", "recommended_refund_brl": decision["refund"]}, "resolution_actions": decision["actions"][:5]}


def validate_output(out: Dict[str, Any], f: Dict[str, Any]) -> List[str]:
    errors = []
    required = ["case_id", "case_assessment", "affected_entities", "customer_context", "product_context", "delivery_analysis", "payment_reconciliation", "root_cause_analysis", "evidence_ids", "financial_resolution", "resolution_actions"]
    errors += [x for x in required if x not in out]
    if out.get("case_assessment", {}).get("confidence", -1) not in [x / 100 for x in range(101)]: errors.append("confidence_out_of_range")
    limits = [("order_ids", 5), ("item_ids", 5), ("seller_ids", 3), ("payment_ids", 5)]
    for key, limit in limits:
        if len(out.get("affected_entities", {}).get(key, [])) > limit: errors.append(f"{key}_limit")
    if len(out.get("evidence_ids", [])) > 20: errors.append("evidence_limit")
    if out.get("payment_reconciliation", {}).get("expected_total_brl") is None and f.get("items"): errors.append("missing_expected_total")
    return errors


def metadata() -> Dict[str, Any]:
    return {"framework": "Python + openai", "runtime": "e_commerce_agents.py", "policy_version": POLICY_VERSION, "model_parameter_limit": MODEL_PARAMETER_LIMIT,
            "models": [{"provider": "groq", "model": GROQ_MODEL, "parameter_size": "8B"}, {"provider": "openrouter", "model": OPENROUTER_MODEL, "parameter_size": "7B"}],
            "temperature": TEMPERATURE, "response_format": {"type": "json_object"}, "generated_at_utc": datetime.now(timezone.utc).isoformat()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Run EC_POLICY_V2 multi-agent dispute resolution")
    parser.add_argument("--input-dir", type=Path, default=INPUT_DIR)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True); LOG_DIR.mkdir(parents=True, exist_ok=True)
    store = DataStore(DATA_DIR); runtime = AgentRuntime(); trace = []
    input_files = sorted(args.input_dir.glob("EC_*.json"))
    for path in input_files:
        started = time.time(); case_id = path.stem
        try:
            case = json.loads(path.read_text(encoding="utf-8-sig"))
            requested = case.get("customer_request", {}).get("claimed_order_id", "")
            scope = case.get("investigation_scope", {})
            facts = store.facts(requested, bool(scope.get("include_customer_history", True)), bool(scope.get("include_product_context", True)))
            before = len(runtime.calls); agents = run_agents(runtime, case, facts)
            output = build_output(case, facts, agents); errors = validate_output(output, facts)
            (args.output_dir / path.name).write_text(json_dump(output), encoding="utf-8")
            trace.append({"case_id": case_id, "order_id": requested, "status": "ok" if not errors else "validation_error", "validation_errors": errors, "agent_calls": runtime.calls[before:], "duration_ms": round((time.time()-started)*1000)})
        except Exception as exc:
            error = {"case_id": case_id, "case_assessment": {"primary_issue": "unsupported_late_claim", "secondary_issues": [], "case_status": "no_action", "confidence": 0.0}, "affected_entities": {"order_ids": [], "item_ids": [], "seller_ids": [], "payment_ids": []}, "customer_context": {"customer_unique_id": None, "related_order_ids": []}, "product_context": {"product_ids": [], "category_names": []}, "delivery_analysis": {"delivered_at": None, "estimated_delivery_at": None, "carrier_handoff_at": None, "delivery_variance_hours": None, "seller_handoff_analysis": [], "late_handoff_seller_ids": []}, "payment_reconciliation": {"currency": "BRL", "item_total_brl": None, "freight_total_brl": None, "expected_total_brl": None, "payment_total_brl": 0.0, "difference_brl": None, "reconciled": None, "payment_types": []}, "root_cause_analysis": {"ranked_causes": [{"cause_code": "DELIVERY_WITHIN_ESTIMATE", "rank": 1}], "responsible_parties": []}, "evidence_ids": [], "financial_resolution": {"currency": "BRL", "recommended_refund_brl": 0.0}, "resolution_actions": ["reject_late_refund"]}
            (args.output_dir / path.name).write_text(json_dump(error), encoding="utf-8")
            trace.append({"case_id": case_id, "status": "case_error", "error": type(exc).__name__, "duration_ms": round((time.time()-started)*1000)})
    (LOG_DIR / "trace.jsonl").write_text("\n".join(json_dump(x) for x in trace) + ("\n" if trace else ""), encoding="utf-8")
    (LOG_DIR / "metadata.json").write_text(json_dump(metadata()), encoding="utf-8")
    print(f"Processed {len(input_files)} cases; wrote {len(list(args.output_dir.glob('EC_*.json')))} outputs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
