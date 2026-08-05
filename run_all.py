import argparse, json
from pathlib import Path
from agents.coordinator import CoordinatorAgent
from agents.verifier_agent import VerifierAgent
from repositories import Repositories
from services.model_client import ModelClient
from shared.constants import DATA_DIR, INPUT_DIR, OUTPUT_DIR, TRACE_PATH, MODEL_NAME
from shared.trace import Trace

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--case"); ap.add_argument("--no-llm", action="store_true"); args=ap.parse_args()
    repos, trace = Repositories(DATA_DIR), Trace(TRACE_PATH); trace.emit("run_start", model=MODEL_NAME, no_llm=args.no_llm)
    model=ModelClient(enabled=not args.no_llm); coordinator=CoordinatorAgent(repos,trace,model); verifier=VerifierAgent(repos,trace); OUTPUT_DIR.mkdir(exist_ok=True)
    paths=sorted(INPUT_DIR.glob("EC_*.json")); paths=[p for p in paths if not args.case or p.stem==args.case]
    for path in paths:
        raw=json.loads(path.read_text(encoding="utf-8")); out=coordinator.run(raw); ok, violations=verifier.verify(out)
        if not ok: raise RuntimeError(f"{raw['case_id']} verifier violations: {violations}")
        (OUTPUT_DIR / path.name).write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); trace.emit("case_complete", case_id=raw["case_id"])
    trace.emit("run_complete", cases=len(paths))

if __name__ == "__main__": main()
