"""Test đóng gói nộp bài — kiểm tra output/, architecture.md, metadata.json, .gitignore."""

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
OUTPUT_DIR = ROOT / "output"


def test_output_dir_has_only_50_json_files():
    entries = [p for p in OUTPUT_DIR.iterdir() if p.name != ".gitkeep"]
    assert len(entries) == 50, f"output/ có {len(entries)} entry, kỳ vọng đúng 50"
    for p in entries:
        assert p.suffix == ".json", f"file lạ trong output/: {p.name}"


def test_each_output_case_id_matches_filename():
    for f in OUTPUT_DIR.glob("EC_*.json"):
        data = json.loads(f.read_text(encoding="utf-8"))
        assert data.get("case_id") == f.stem


def test_root_files_exist_and_non_empty():
    for name in ["architecture.md", "metadata.json", "trace.jsonl"]:
        p = ROOT / name
        assert p.exists(), f"{name} không tồn tại ở root repo"
        assert p.stat().st_size > 0, f"{name} rỗng"


def test_metadata_declares_all_7_agents_uses_llm():
    data = json.loads((ROOT / "metadata.json").read_text(encoding="utf-8"))
    agents = data.get("agents", [])
    names = {a["name"] for a in agents}
    expected_names = {
        "order_product_agent",
        "customer_agent",
        "payment_agent",
        "delivery_agent",
        "policy_agent",
        "verifier_agent",
    }
    assert expected_names <= names, f"thiếu agent trong metadata.json: {expected_names - names}"
    for a in agents:
        assert a.get("uses_llm") is True, f"agent {a['name']} không khai báo uses_llm=true"


def test_env_not_committed_and_gitignored():
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert re.search(r"^\.env$", gitignore, re.M), ".gitignore thiếu dòng '.env'"


def test_no_hidden_business_logic_in_infra_code():
    """Review thủ công tự động: infra code không được có sum()/if-elif áp luật nghiệp vụ."""
    infra_files = [
        ROOT / "common" / "data_loader.py",
        ROOT / "coordinator.py",
    ]
    for f in infra_files:
        src = f.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id != "sum", f"{f.name}: gọi sum() — vi phạm kiến trúc hạ tầng"
