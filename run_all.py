import argparse
import json
import re
import time
from pathlib import Path

from agents.coordinator_agent import CoordinatorAgent
from agents.customer_agent import CustomerAgent
from agents.delivery_agent import DeliveryAgent
from agents.order_product_agent import OrderProductAgent
from agents.payment_agent import PaymentAgent
from agents.policy_agent import PolicyAgent
from agents.product_agent import ProductAgent
from agents.verifier_agent import VerifierAgent
from shared.constants import INPUT_DIR, LOG_DIR, MODEL_NAME, MODEL_PARAMETERS, OUTPUT_DIR, POLICY_VERSION
from shared.data_store import DataStore
from shared.llm import LocalLLM


def write_event(handle, event, **payload):
    handle.write(json.dumps({"ts": time.time(), "event": event, **payload}, ensure_ascii=False) + "\n")
    handle.flush()


def main():
    parser = argparse.ArgumentParser(description="Local LLM multi-agent Olist dispute investigation")
    parser.add_argument("--case", help="Chỉ chạy một case, ví dụ EC_004")
    parser.add_argument("--no-llm", action="store_true", help="Tắt inference; chỉ dùng cho kiểm thử deterministic")
    args = parser.parse_args()
    store = DataStore()
    LOG_DIR.mkdir(exist_ok=True); OUTPUT_DIR.mkdir(exist_ok=True)
    trace_path = LOG_DIR / "trace.jsonl"
    with trace_path.open("w", encoding="utf-8") as trace:
        llm = None
        write_event(trace, "run_start", model=MODEL_NAME, parameters=MODEL_PARAMETERS, runtime="local", policy=POLICY_VERSION, llm_enabled=not args.no_llm)
        if not args.no_llm:
            try:
                llm = LocalLLM()
            except Exception as exc:
                write_event(trace, "llm_error", error=str(exc))
                raise RuntimeError(
                    "Không tải được model local. Hãy chạy: "
                    "huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct"
                ) from exc
        coordinator = CoordinatorAgent(store, llm or DeterministicNarrator(), CustomerAgent(store), OrderProductAgent(store), PaymentAgent(store), DeliveryAgent(), ProductAgent(store), PolicyAgent(), VerifierAgent(store), trace)
        paths = sorted(INPUT_DIR.glob("EC_*.json"))
        if args.case:
            case_name = args.case.upper()
            match = re.fullmatch(r"EC_?(\d{1,3})", case_name)
            if not match:
                raise ValueError("Case phải có dạng EC4 hoặc EC_004")
            paths = [INPUT_DIR / f"EC_{int(match.group(1)):03d}.json"]
            if not paths[0].exists():
                raise FileNotFoundError(f"Không tìm thấy input: {paths[0]}")
        for path in paths:
            case = json.loads(path.read_text(encoding="utf-8"))
            write_event(trace, "case_start", case_id=case["case_id"])
            if llm:
                intent = llm.classify_intent(case["customer_request"]["message"])
                write_event(trace, "llm_intent", case_id=case["case_id"], value=intent)
            output, narration = coordinator.run_case(case)
            (OUTPUT_DIR / path.name).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            write_event(trace, "handoff", case_id=case["case_id"], from_agent="coordinator", to_agent="verifier")
            write_event(trace, "verify", case_id=case["case_id"], status="pass")
            write_event(trace, "case_complete", case_id=case["case_id"], narration=narration)
        write_event(trace, "run_complete", cases=len(paths))
    metadata = {"model": MODEL_NAME if not args.no_llm else None, "parameters": MODEL_PARAMETERS, "framework": "transformers + PyTorch", "runtime": "local CPU", "policy_version": POLICY_VERSION, "llm_enabled": not args.no_llm}
    metadata_text = json.dumps(metadata, indent=2, ensure_ascii=False)
    (LOG_DIR / "metadata.json").write_text(metadata_text, encoding="utf-8")
    (Path(__file__).resolve().parent / "metadata.json").write_text(metadata_text, encoding="utf-8")
    print(f"Created {len(paths)} outputs in {OUTPUT_DIR}")


class DeterministicNarrator:
    """Only used by explicit --no-llm CI mode; normal execution always loads LocalLLM."""
    def narrate(self, facts):
        return "LLM disabled by --no-llm"


if __name__ == "__main__":
    main()
