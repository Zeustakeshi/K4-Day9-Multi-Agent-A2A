import json
from pathlib import Path
from agents.verifier_agent import VerifierAgent
from repositories import Repositories
from shared.constants import DATA_DIR, OUTPUT_DIR

def test_fifty_inputs_and_outputs():
    assert len(list(Path("input").glob("EC_*.json"))) == 50
    files=list(OUTPUT_DIR.glob("EC_*.json")); assert len(files)==50
    verifier=VerifierAgent(Repositories(DATA_DIR), type("T",(),{"emit":lambda *a,**k:None})())
    for p in files:
        out=json.loads(p.read_text(encoding="utf-8")); ok, violations=verifier.verify(out); assert ok, (p,violations)
