from shared.policy_engine import decide

class PolicyAgent:
    name = "policy_agent"
    def run(self, facts):
        return decide(facts)
