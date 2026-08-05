from services.policy_engine import apply_policy
from shared.schemas import Handoff

class PolicyAgent:
    name = "policy"
    def __init__(self, trace): self.trace = trace
    def run(self, case_id, facts):
        result = apply_policy(facts); h = Handoff(self.name, case_id, result, [f"policy:{result['ranked_causes'][0]['cause_code']}"])
        self.trace.emit("finding", agent=self.name, case_id=case_id, facts=result); return h
