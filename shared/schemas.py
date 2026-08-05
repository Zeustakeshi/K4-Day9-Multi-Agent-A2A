from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

@dataclass
class Handoff:
    agent: str
    case_id: str
    facts: dict[str, Any] = field(default_factory=dict)
    evidence_ids: list[str] = field(default_factory=list)

@dataclass
class CaseInput:
    case_id: str
    claimed_order_id: str
    customer_request: dict[str, Any]
    investigation_scope: dict[str, Any]
    policy_version: str

def money(value: Decimal | float | str | None) -> float:
    return float(Decimal(str(value or 0)).quantize(Decimal("0.01")))
