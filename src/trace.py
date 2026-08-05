"""Trace logger - writes one JSON line per agent/LLM call for the current run.

Per README.md section 8, trace.jsonl must reflect only the latest run (no
append across runs), so the file is truncated once at the start of a run.
"""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone


class TraceLogger:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # Truncate at the start of each run.
        open(self.path, "w", encoding="utf-8").close()

    def log(self, **fields) -> None:
        entry = {"timestamp": datetime.now(timezone.utc).isoformat(), **fields}
        line = json.dumps(entry, ensure_ascii=False) + "\n"
        with self._lock:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(line)
