"""Test trace.jsonl sinh ra từ 1 lượt chạy `python coordinator.py --all` thật."""

import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
TRACE_FILE = ROOT / "trace.jsonl"

REQUIRED_KEYS = {"case_id", "phase", "agent", "timestamp", "model_used", "status"}
EXPECTED_AGENTS_PER_CASE = {
    "order_product_agent",
    "customer_agent",
    "payment_agent",
    "delivery_agent",
    "policy_agent",
    "verifier_agent",
}


def _read_trace():
    assert TRACE_FILE.exists(), "trace.jsonl chưa tồn tại — chạy `python coordinator.py --all` trước"
    lines = [json.loads(l) for l in TRACE_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert lines, "trace.jsonl rỗng"
    return lines


def test_every_line_has_required_fields():
    for entry in _read_trace():
        missing = REQUIRED_KEYS - entry.keys()
        assert not missing, f"thiếu field {missing} trong dòng: {entry}"
        assert entry["model_used"], f"model_used rỗng/null: {entry}"


def test_agent_failed_lines_are_flagged():
    for entry in _read_trace():
        if entry["status"] != "OK":
            assert "error" in entry, f"status khác OK nhưng thiếu 'error': {entry}"


def test_each_case_has_a_trace_entry_for_agents_it_reached():
    lines = _read_trace()
    by_case: dict[str, set[str]] = {}
    for entry in lines:
        by_case.setdefault(entry["case_id"], set()).add(entry["agent"])

    for case_id, agents in by_case.items():
        assert agents, f"{case_id}: không có agent nào trong trace"
        assert agents <= EXPECTED_AGENTS_PER_CASE, f"{case_id}: agent lạ {agents - EXPECTED_AGENTS_PER_CASE}"
