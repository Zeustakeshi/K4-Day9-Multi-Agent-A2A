"""Entry point: runs the 6-agent pipeline over all input/EC_*.json cases and
writes matching files into output/.
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from coordinator import run_case  # noqa: E402
from data_layer import DataStore  # noqa: E402
from trace import TraceLogger  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(ROOT, "input")
OUTPUT_DIR = os.path.join(ROOT, "output")
TRACE_PATH = os.path.join(ROOT, "logging", "trace.jsonl")
MAX_WORKERS = 2


def process_case(data_store, trace_logger, filename: str) -> tuple[str, bool, list[str], Exception | None]:
    case_path = os.path.join(INPUT_DIR, filename)
    with open(case_path, encoding="utf-8") as f:
        case = json.load(f)

    try:
        output, is_valid, issues = run_case(data_store, case, trace_logger)
        out_path = os.path.join(OUTPUT_DIR, filename)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        return case["case_id"], is_valid, issues, None
    except Exception as exc:  # noqa: BLE001
        trace_logger.log(case_id=case.get("case_id"), agent="coordinator", error=str(exc))
        return case.get("case_id", filename), False, [], exc


def main() -> None:
    data_store = DataStore.load()
    trace_logger = TraceLogger(TRACE_PATH)

    case_files = sorted(f for f in os.listdir(INPUT_DIR) if f.startswith("EC_") and f.endswith(".json"))

    ok_count = 0
    fail_count = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            pool.submit(process_case, data_store, trace_logger, filename): filename
            for filename in case_files
        }
        for future in as_completed(futures):
            case_id, is_valid, issues, exc = future.result()
            if exc is not None:
                print(f"[{case_id}] FAILED: {exc}")
                fail_count += 1
            else:
                status = "OK" if is_valid else f"OK-WITH-WARNINGS: {issues}"
                print(f"[{case_id}] {status}")
                ok_count += 1

    print(f"\nDone. {ok_count} succeeded, {fail_count} failed out of {len(case_files)}.")


if __name__ == "__main__":
    main()
