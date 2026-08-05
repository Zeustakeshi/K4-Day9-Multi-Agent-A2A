"""JSONL audit trace for the latest real batch run."""

from hashlib import sha256
import itertools
import json
from pathlib import Path
import re
from typing import Any

from pydantic import BaseModel


SECRET_VALUE_PATTERN = re.compile(r"sk-(?:or-v1-)?[A-Za-z0-9_-]{16,}")
SENSITIVE_FIELD_PATTERN = re.compile(
    (
        r'("(?:api[_-]?key|openrouter[_-]?api[_-]?key|x[_-]?api[_-]?key|'
        r'authorization|secret|client[_-]?secret|access[_-]?token|'
        r'refresh[_-]?token|token|password|cookie)"\s*:\s*)'
        r'"(?:\\.|[^"])*"'
    ),
    flags=re.IGNORECASE,
)


def _json_default(value: BaseModel) -> dict[str, Any]:
    return value.model_dump(mode="json", exclude_none=False)


def _utc_timestamp() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()


def artifact_digest(value: Any) -> str:
    body = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        default=_json_default,
    )
    return sha256(body.encode("utf-8")).hexdigest()


def redact_trace_line(line: str) -> str:
    secret_redacted = SECRET_VALUE_PATTERN.sub("[REDACTED]", line)
    return SENSITIVE_FIELD_PATTERN.sub(r'\1"[REDACTED]"', secret_redacted)


class TraceWriter:
    """Append safe structured events after one explicit reset per batch."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.run_id = ""
        self.sequence = itertools.count(1)

    def reset(self, run_id: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8")
        self.run_id = run_id
        self.sequence = itertools.count(1)

    def emit(self, event_type: str, case_id: str | None, **details: Any) -> None:
        event = {
            "timestamp_utc": _utc_timestamp(),
            "run_id": self.run_id,
            "sequence": next(self.sequence),
            "case_id": case_id,
            "event_type": event_type,
            **details,
        }
        line = redact_trace_line(
            json.dumps(
                event,
                ensure_ascii=False,
                separators=(",", ":"),
                default=_json_default,
            )
        )
        with self.path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(line + "\n")
