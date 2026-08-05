import csv
from pathlib import Path

class CsvRepository:
    def __init__(self, path: Path, key: str | None = None):
        with path.open(encoding="utf-8-sig", newline="") as f: self.rows=list(csv.DictReader(f))
        self.by_id={r[key]:r for r in self.rows} if key else {}
    def get(self, key): return self.by_id.get(key)
