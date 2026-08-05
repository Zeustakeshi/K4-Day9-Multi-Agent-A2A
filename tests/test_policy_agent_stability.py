"""Test ổn định Policy Agent — chạy 5 lần liên tiếp trên CÙNG 1 input (EC_002)."""

from common.llm_client import call_agent
from tests.conftest import build_dossier


def test_EC_002_stable_across_five_runs(store, prompts):
    dossier = build_dossier(store, prompts, "EC_002")

    primary_issues = []
    for _ in range(5):
        result, _ = call_agent(prompts["policy_agent"], dossier, "policy_agent")
        primary_issues.append(result["primary_issue"])

    assert all(p == "late_delivery_seller" for p in primary_issues), primary_issues
