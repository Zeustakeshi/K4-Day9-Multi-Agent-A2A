"""Exercise all eight logical handoffs with a scripted, network-free LLM."""

import json
from pathlib import Path

from pydantic import SecretStr
import pytest

from ecommerce_a2a.config import AppSettings, MODEL_NAME
from ecommerce_a2a.data_repository import OlistRepository
from ecommerce_a2a.llm_client import CompletionTelemetry, StructuredCompletion
from ecommerce_a2a.pipeline import InvestigationPipeline
from ecommerce_a2a.schemas import (
    AffectedEntities,
    CaseAssessment,
    CaseOutput,
    CaseStatus,
    CustomerContext,
    CustomerFinding,
    DeliveryAnalysis,
    DeliveryFinding,
    DomainInvestigationFinding,
    FinancialResolution,
    InvestigationPlan,
    OrderProductFinding,
    PaymentFinding,
    PaymentReconciliation,
    PrimaryIssue,
    ProductContext,
    RankedCause,
    ResolutionAction,
    RootCauseAnalysis,
    RootCauseCode,
    SellerHandoffAnalysis,
    PolicyDecision,
    VerificationResult,
    VerificationVerdict,
)
from ecommerce_a2a.trace import TraceWriter


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class ScriptedLLM:
    def __init__(self, responses) -> None:
        self.responses = iter(responses)
        self.contracts: list[str] = []

    def complete(self, system_prompt, payload, response_model, **kwargs):
        value = next(self.responses)
        assert isinstance(value, response_model)
        self.contracts.append(response_model.__name__)
        telemetry = CompletionTelemetry(
            request_id=f"offline-{len(self.contracts)}",
            provider_model=MODEL_NAME,
            duration_ms=0.0,
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        )
        return StructuredCompletion(value=value, telemetry=telemetry)


def _scripted_responses(facts):
    case_id = facts.case_input.case_id
    customer_context = CustomerContext(
        customer_unique_id=facts.customer.customer_unique_id,
        related_order_ids=facts.customer.related_order_ids,
    )
    product_context = ProductContext(
        product_ids=facts.order_product.product_ids,
        category_names=facts.order_product.category_names,
    )
    reconciliation = PaymentReconciliation(
        currency="BRL",
        item_total_brl=facts.order_product.item_total_brl,
        freight_total_brl=facts.order_product.freight_total_brl,
        expected_total_brl=facts.order_product.expected_total_brl,
        payment_total_brl=facts.payment.payment_total_brl,
        difference_brl=facts.payment.difference_brl,
        reconciled=True,
        payment_types=facts.payment.payment_types,
    )
    seller_handoffs = list(
        map(
            lambda item: SellerHandoffAnalysis(
                seller_id=item.seller_id,
                shipping_limit_at=item.earliest_shipping_limit_at,
                handoff_variance_hours=item.handoff_variance_hours,
                late_handoff=False,
            ),
            facts.delivery.seller_handoffs,
        )
    )
    delivery_analysis = DeliveryAnalysis(
        delivered_at=facts.delivery.delivered_at,
        estimated_delivery_at=facts.delivery.estimated_delivery_at,
        carrier_handoff_at=facts.delivery.carrier_handoff_at,
        delivery_variance_hours=facts.delivery.delivery_variance_hours,
        seller_handoff_analysis=seller_handoffs,
        late_handoff_seller_ids=[],
    )
    assessment = CaseAssessment(
        primary_issue=PrimaryIssue.UNSUPPORTED_LATE_CLAIM,
        secondary_issues=[],
        case_status=CaseStatus.NO_ACTION,
        confidence=0.9,
    )
    root_cause = RootCauseAnalysis(
        ranked_causes=[
            RankedCause(cause_code=RootCauseCode.DELIVERY_WITHIN_ESTIMATE, rank=1)
        ],
        responsible_parties=[],
    )
    financial = FinancialResolution(currency="BRL", recommended_refund_brl=0)
    actions = [ResolutionAction.REJECT_LATE_REFUND]
    policy_evidence = "policy:DELIVERY_WITHIN_ESTIMATE"
    evidence_ids = [
        *facts.evidence_catalog.order_ids,
        *facts.evidence_catalog.item_ids,
        *facts.evidence_catalog.payment_ids,
        policy_evidence,
    ]
    output = CaseOutput(
        case_id="EC_002",
        case_assessment=assessment,
        affected_entities=AffectedEntities(
            order_ids=[facts.order.order_id],
            item_ids=facts.order_product.item_ids,
            seller_ids=facts.order_product.seller_ids,
            payment_ids=facts.payment.payment_ids,
        ),
        customer_context=customer_context,
        product_context=product_context,
        delivery_analysis=delivery_analysis,
        payment_reconciliation=reconciliation,
        root_cause_analysis=root_cause,
        evidence_ids=evidence_ids,
        financial_resolution=financial,
        resolution_actions=actions,
    )
    customer_finding = CustomerFinding(
        case_id=case_id,
        customer_context=customer_context,
        repeat_customer=False,
        summary="Customer facts checked.",
    )
    order_product_finding = OrderProductFinding(
        case_id=case_id,
        order_status=facts.order.order_status,
        affected_order_ids=[facts.order.order_id],
        affected_item_ids=facts.order_product.item_ids,
        affected_seller_ids=facts.order_product.seller_ids,
        product_context=product_context,
        multi_item_order=False,
        multi_seller_order=False,
        multiple_categories=False,
        summary="Order and product facts checked.",
    )
    payment_finding = PaymentFinding(
        case_id=case_id,
        affected_payment_ids=facts.payment.payment_ids,
        split_payment=False,
        reconciliation=reconciliation,
        summary="Payments reconciled.",
    )
    delivery_finding = DeliveryFinding(
        case_id=case_id,
        delivered_late=False,
        analysis=delivery_analysis,
        summary="Delivery facts checked.",
    )
    return (
        InvestigationPlan(
            case_id=case_id,
            customer_assignment="Check customer facts.",
            order_product_assignment="Check order and product facts.",
            payment_assignment="Reconcile payment facts.",
            delivery_assignment="Check delivery facts.",
            policy_constraints=["Use EC_POLICY_V2."],
        ),
        DomainInvestigationFinding(
            case_id=case_id,
            customer_finding=customer_finding,
            order_product_finding=order_product_finding,
            payment_finding=payment_finding,
            delivery_finding=delivery_finding,
            summary="Domain investigation complete.",
        ),
        PolicyDecision(
            case_id=case_id,
            case_assessment=assessment,
            root_cause_analysis=root_cause,
            financial_resolution=financial,
            resolution_actions=actions,
            policy_evidence_ids=[policy_evidence],
            summary="Policy applied.",
        ),
        VerificationResult(
            case_id=case_id,
            verdict=VerificationVerdict.APPROVED,
            issues=[],
            corrections_applied=[],
            verified_output=output,
        ),
    )


def test_fixed_flow_with_scripted_llm_writes_only_to_tmp_path(tmp_path) -> None:
    repository = OlistRepository(PROJECT_ROOT / "data")
    case_input = repository.load_cases(PROJECT_ROOT / "input")[0]
    facts = repository.build_case_facts(case_input)
    settings = AppSettings(project_root=tmp_path, api_key=SecretStr("offline-dummy"))
    settings.output_dir.mkdir(parents=True)
    trace = TraceWriter(settings.trace_path)
    trace.reset("offline-pipeline")
    llm = ScriptedLLM(_scripted_responses(facts))
    pipeline = InvestigationPipeline(settings, repository, llm, trace)
    output_path = pipeline.process_case(case_input)
    output_payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert output_path.parent == tmp_path / "output"
    assert output_path.name == "EC_001.json"
    assert output_payload["case_id"] == "EC_001"
    assert len(llm.contracts) == 4
    assert llm.contracts == [
        "InvestigationPlan",
        "DomainInvestigationFinding",
        "PolicyDecision",
        "VerificationResult",
    ]


def test_staged_publish_replaces_artifacts_only_after_completion(tmp_path) -> None:
    settings = AppSettings(project_root=tmp_path, api_key=SecretStr("offline-dummy"))
    settings.output_dir.mkdir(parents=True)
    (settings.output_dir / ".gitkeep").write_text("", encoding="utf-8")
    (settings.output_dir / "old.json").write_text("{}", encoding="utf-8")
    settings.trace_path.parent.mkdir(parents=True)
    settings.trace_path.write_text("old trace\n", encoding="utf-8")
    settings.metadata_path.write_text(
        json.dumps({"last_run": None}),
        encoding="utf-8",
    )
    staging_root = tmp_path / ".run_artifacts" / "offline-publish"
    staged_output = staging_root / "output"
    staged_output.mkdir(parents=True)
    (staged_output / ".gitkeep").write_text("", encoding="utf-8")
    (staged_output / "new.json").write_text("{}", encoding="utf-8")
    trace = TraceWriter(staging_root / "trace.jsonl")
    trace.reset("offline-publish")
    trace.emit("run_completed", None)
    pipeline = InvestigationPipeline(settings, None, None, trace)
    pipeline.active_output_dir = staged_output
    pipeline._publish_staged_run(staging_root, "offline-publish", 50)
    metadata = json.loads(settings.metadata_path.read_text(encoding="utf-8"))
    assert (settings.output_dir / "new.json").exists()
    assert (settings.output_dir / "old.json").exists() is False
    assert "run_completed" in settings.trace_path.read_text(encoding="utf-8")
    assert metadata["last_run"]["completed_cases"] == 50


def test_staged_publish_rolls_back_all_public_artifacts(tmp_path) -> None:
    settings = AppSettings(project_root=tmp_path, api_key=SecretStr("offline-dummy"))
    settings.output_dir.mkdir(parents=True)
    (settings.output_dir / ".gitkeep").write_text("", encoding="utf-8")
    (settings.output_dir / "old.json").write_text("old", encoding="utf-8")
    settings.trace_path.parent.mkdir(parents=True)
    settings.trace_path.write_text("old trace\n", encoding="utf-8")
    original_metadata = json.dumps({"last_run": None})
    settings.metadata_path.write_text(original_metadata, encoding="utf-8")
    staging_root = tmp_path / ".run_artifacts" / "offline-rollback"
    staged_output = staging_root / "output"
    staged_output.mkdir(parents=True)
    (staged_output / ".gitkeep").write_text("", encoding="utf-8")
    (staged_output / "new.json").write_text("new", encoding="utf-8")
    missing_trace = TraceWriter(staging_root / "missing-trace.jsonl")
    pipeline = InvestigationPipeline(settings, None, None, missing_trace)
    pipeline.active_output_dir = staged_output
    with pytest.raises(FileNotFoundError):
        pipeline._publish_staged_run(staging_root, "offline-rollback", 50)
    assert (settings.output_dir / "old.json").read_text(encoding="utf-8") == "old"
    assert (settings.output_dir / "new.json").exists() is False
    assert settings.trace_path.read_text(encoding="utf-8") == "old trace\n"
    assert settings.metadata_path.read_text(encoding="utf-8") == original_metadata
