"""Integration test: đối chiếu output/ thật (đã chạy `python coordinator.py --all`)
với tests/fixtures/expected_primary_issues.json — KHÔNG tự sửa để ép khớp 100%."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
OUTPUT_DIR = ROOT / "output"

EVIDENCE_ID_PATTERN = re.compile(
    r"^(order:.+|item:.+:\d+|payment:.+:\d+|seller:.+|policy:[A-Z_]+)$"
)


def test_all_50_output_files_exist():
    files = sorted(OUTPUT_DIR.glob("EC_*.json"))
    names = {f.name for f in files}
    expected = {f"EC_{i:03d}.json" for i in range(1, 51)}
    missing = expected - names
    assert not missing, f"thiếu file: {sorted(missing)}"


def test_every_output_file_is_valid_json_with_case_id_matching_filename():
    for f in sorted(OUTPUT_DIR.glob("EC_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        assert data.get("case_id") == f.stem, f"{f.name}: case_id bên trong không khớp tên file"


def test_no_malformed_evidence_ids():
    bad = []
    for f in sorted(OUTPUT_DIR.glob("EC_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for eid in data.get("evidence_ids", []):
            if not EVIDENCE_ID_PATTERN.match(eid):
                bad.append((f.name, eid))
    assert not bad, f"evidence_id sai format: {bad}"


def test_primary_issue_matches_expected_fixture_report(expected_primary_issues):
    matched, mismatched = [], []
    for case_id, expected in sorted(expected_primary_issues.items()):
        f = OUTPUT_DIR / f"{case_id}.json"
        if not f.exists():
            mismatched.append((case_id, expected, "FILE_MISSING"))
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        actual = (data.get("case_assessment") or {}).get("primary_issue")
        if actual == expected:
            matched.append(case_id)
        else:
            mismatched.append((case_id, expected, actual))

    print(f"\n{len(matched)}/{len(expected_primary_issues)} case khớp primary_issue")
    if mismatched:
        print("Case lệch:")
        for case_id, expected, actual in mismatched:
            print(f"  {case_id}: expected={expected} actual={actual}")

    # Báo cáo trung thực — không assert 100% cứng vì đây là LLM free-tier, nhưng
    # phải log rõ ràng để người dùng tự xem xét (theo 03_TEST_CASE_INSTRUCTION.md).
    assert len(mismatched) == 0, f"{len(mismatched)} case lệch — xem log ở trên"
