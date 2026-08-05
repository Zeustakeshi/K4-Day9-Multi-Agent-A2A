"""Trace behavior is verified only against a temporary path."""

import json

from ecommerce_a2a.trace import TraceWriter


def test_trace_reset_and_emit_are_jsonl(tmp_path) -> None:
    trace_path = tmp_path / "trace.jsonl"
    provider_secret = "sk-" + "or-" + "v1-" + ("x" * 20)
    writer = TraceWriter(trace_path)
    writer.reset("offline-test-run")
    writer.emit(
        "test_event",
        "EC_001",
        agent="test_agent",
        authorization="must-not-survive",
        client_secret="must-not-survive",
        refresh_token="must-not-survive",
        password="must-not-survive",
        cookie="must-not-survive",
        opaque_value=provider_secret,
    )
    lines = trace_path.read_text(encoding="utf-8").splitlines()
    event = json.loads(lines[0])
    assert len(lines) == 1
    assert event["run_id"] == "offline-test-run"
    assert event["sequence"] == 1
    assert event["case_id"] == "EC_001"
    assert event["authorization"] == "[REDACTED]"
    assert event["client_secret"] == "[REDACTED]"
    assert event["refresh_token"] == "[REDACTED]"
    assert event["password"] == "[REDACTED]"
    assert event["cookie"] == "[REDACTED]"
    assert event["opaque_value"] == "[REDACTED]"
