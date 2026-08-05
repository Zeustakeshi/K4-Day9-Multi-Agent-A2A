from agents.delivery_agent import DeliveryAgent
from agents.verifier_agent import VerifierAgent
from repositories import Repositories
from shared.constants import DATA_DIR

class NullTrace:
    def emit(self, *args, **kwargs): pass

class R:
    class Orders:
        def get(self, _): return {}
    orders=Orders()

def test_delivery_equal_and_missing_timestamps_are_safe():
    a=DeliveryAgent(R(), NullTrace())
    facts={"order":{"order_delivered_customer_date":"2020-01-01 00:00:00","order_estimated_delivery_date":"2020-01-01 00:00:00","order_delivered_carrier_date":None},"rows":[]}
    x=a.run("x",facts).facts; assert x["delivery_variance_hours"]==0.0 and x["delivery_late"] is False and x["seller_handoff_analysis"]==[]
    facts["order"]["order_delivered_customer_date"]=None; assert a.run("x",facts).facts["delivery_variance_hours"] is None

def test_verifier_array_cap():
    import json
    from pathlib import Path
    out=json.loads(Path("output/EC_001.json").read_text()); out["evidence_ids"] = out["evidence_ids"] * 5
    ok, violations=VerifierAgent(Repositories(DATA_DIR), NullTrace()).verify(out); assert not ok and any("array cap" in x for x in violations)
