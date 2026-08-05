from pathlib import Path
from agents.verifier_agent import VerifierAgent
from repositories import Repositories
from shared.constants import DATA_DIR

def verifier(): return VerifierAgent(Repositories(DATA_DIR), type("T",(),{"emit":lambda *a,**k:None})())
def test_bad_evidence_format_is_rejected():
    import copy, json
    o=json.loads(Path("output/EC_001.json").read_text()); o["evidence_ids"].append("not-an-id"); assert not verifier().verify(o)[0]
def test_refund_status_consistency_is_rejected():
    import copy, json
    o=json.loads(Path("output/EC_001.json").read_text()); o["financial_resolution"]["recommended_refund_brl"] += 1; assert not verifier().verify(o)[0]
