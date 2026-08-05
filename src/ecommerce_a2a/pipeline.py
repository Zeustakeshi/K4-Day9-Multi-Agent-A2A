"""Fixed eight-call multi-agent orchestration for all 50 cases."""

from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
from typing import Any, TypeVar
from uuid import uuid4

from pydantic import BaseModel

from ecommerce_a2a.config import AppSettings, EXPECTED_CASE_COUNT, MODEL_NAME
from ecommerce_a2a.data_repository import OlistRepository
from ecommerce_a2a.llm_client import OpenRouterLLM, StructuredCompletion
from ecommerce_a2a.prompts import (
    COORDINATOR_PLANNING_PROMPT,
    COORDINATOR_SYNTHESIS_PROMPT,
    CUSTOMER_PROMPT,
    DELIVERY_PROMPT,
    DOMAIN_INVESTIGATION_PROMPT,
    ORDER_PRODUCT_PROMPT,
    PAYMENT_PROMPT,
    POLICY_PROMPT,
    VERIFIER_PROMPT,
)
from ecommerce_a2a.schemas import (
    AffectedEntities,
    CaseFacts,
    CaseInput,
    CaseOutput,
    CustomerFinding,
    DeliveryFinding,
    DomainInvestigationFinding,
    InvestigationPlan,
    OrderProductFinding,
    PaymentFinding,
    PolicyDecision,
    PrimaryIssue,
    ResolutionAction,
    VerificationResult,
)
from ecommerce_a2a.trace import TraceWriter, artifact_digest
from ecommerce_a2a.validate_cli import validate_output_directory


ResponseT = TypeVar("ResponseT", bound=BaseModel)


def _safe_copy_file(src: Path, dst: Path) -> None:
    try:
        shutil.copy2(src, dst)
    except FileNotFoundError:
        pass


def _restore_file(backup: Path, target: Path) -> None:
    target.unlink(missing_ok=True)
    _safe_copy_file(backup, target)


def _safe_copy_dir(src: Path, dst: Path) -> None:
    try:
        shutil.copytree(src, dst)
    except FileNotFoundError:
        dst.mkdir(parents=True, exist_ok=True)


def _restore_dir(backup: Path, target: Path) -> None:
    shutil.rmtree(target, ignore_errors=True)
    _safe_copy_dir(backup, target)


class InvestigationPipeline:
    """Every case follows the same ordered set of specialist handoffs."""

    def __init__(
        self,
        settings: AppSettings,
        repository: OlistRepository,
        llm: OpenRouterLLM,
        trace: TraceWriter,
    ) -> None:
        self.settings = settings
        self.repository = repository
        self.llm = llm
        self.trace = trace
        self.active_output_dir = settings.output_dir

    @classmethod
    def from_settings(cls, settings: AppSettings) -> "InvestigationPipeline":
        return cls(
            settings=settings,
            repository=OlistRepository(settings.data_dir),
            llm=OpenRouterLLM(settings),
            trace=TraceWriter(settings.trace_path),
        )

    def run(self) -> tuple[Path, ...]:
        cases = self.repository.load_cases(self.settings.input_dir)
        run_id = uuid4().hex
        staging_root = self.settings.project_root / ".run_artifacts" / run_id
        self.active_output_dir = staging_root / "output"
        self.trace = TraceWriter(staging_root / "trace.jsonl")
        self._prepare_staging_directory(staging_root)
        self.trace.reset(run_id)
        self.trace.emit(
            "run_started",
            None,
            expected_cases=EXPECTED_CASE_COUNT,
            model=MODEL_NAME,
            logical_calls_per_case=4,
        )
        output_paths: list[Path] = []
        for case_input in cases:
            output_paths.append(self.process_case(case_input))
        validated_outputs = validate_output_directory(self.active_output_dir)
        self.trace.emit(
            "run_completed",
            None,
            completed_cases=len(validated_outputs),
            generated_files=list(map(lambda path: path.name, output_paths)),
        )
        self._publish_staged_run(staging_root, run_id, len(validated_outputs))
        return tuple(
            map(
                lambda output: self.settings.output_dir / f"{output.case_id}.json",
                validated_outputs,
            )
        )

    def process_case(self, case_input: CaseInput) -> Path:
        facts = self.repository.build_case_facts(case_input)
        case_id = case_input.case_id
        self.trace.emit(
            "case_started",
            case_id,
            order_id=case_input.customer_request.claimed_order_id,
            facts_sha256=artifact_digest(facts),
        )

        plan = self._invoke(
            agent="coordinator_planning",
            sender="pipeline",
            recipient="domain_specialist_agent",
            prompt=COORDINATOR_PLANNING_PROMPT,
            payload={"case_input": case_input, "fact_inventory": facts},
            response_model=InvestigationPlan,
            case_id=case_id,
        )
        domain_findings = self._invoke(
            agent="domain_specialist_agent",
            sender="coordinator_planning",
            recipient="policy_agent",
            prompt=DOMAIN_INVESTIGATION_PROMPT,
            payload={
                "case_input": case_input,
                "assignment": plan,
                "facts": facts,
            },
            response_model=DomainInvestigationFinding,
            case_id=case_id,
        )
        customer = domain_findings.customer_finding
        order_product = domain_findings.order_product_finding
        payment = domain_findings.payment_finding
        delivery = domain_findings.delivery_finding

        policy = self._invoke(
            agent="policy_agent",
            sender="domain_specialist_agent",
            recipient="verifier_agent",
            prompt=POLICY_PROMPT,
            payload={
                "case_input": case_input,
                "facts": facts,
                "customer_finding": customer,
                "order_product_finding": order_product,
                "payment_finding": payment,
                "delivery_finding": delivery,
            },
            response_model=PolicyDecision,
            case_id=case_id,
        )
        is_seller_late = bool(policy.case_assessment.primary_issue == PrimaryIssue.LATE_DELIVERY_SELLER)
        seller_evidence = {
            True: list(map(lambda sid: f"seller:{sid}", delivery.analysis.late_handoff_seller_ids)),
            False: [],
        }[is_seller_late]
        draft = CaseOutput(
            case_id=case_id,
            case_assessment=policy.case_assessment,
            affected_entities=AffectedEntities(
                order_ids=[facts.order.order_id],
                item_ids=facts.order_product.item_ids,
                seller_ids=facts.order_product.seller_ids,
                payment_ids=facts.payment.payment_ids,
            ),
            customer_context=customer.customer_context,
            product_context=order_product.product_context,
            delivery_analysis=delivery.analysis,
            payment_reconciliation=payment.reconciliation,
            root_cause_analysis=policy.root_cause_analysis,
            evidence_ids=[
                *facts.evidence_catalog.order_ids,
                *facts.evidence_catalog.item_ids,
                *facts.evidence_catalog.payment_ids,
                *seller_evidence,
                *policy.policy_evidence_ids,
            ][:20],
            financial_resolution=policy.financial_resolution,
            resolution_actions=policy.resolution_actions,
        )
        verification = self._invoke(
            agent="verifier_agent",
            sender="policy_agent",
            recipient="output_writer",
            prompt=VERIFIER_PROMPT,
            payload={
                "immutable_facts": facts,
                "customer_finding": customer,
                "order_product_finding": order_product,
                "payment_finding": payment,
                "delivery_finding": delivery,
                "policy_decision": policy,
                "draft_output": draft,
            },
            response_model=VerificationResult,
            case_id=case_id,
        )
        from itertools import chain

        verified_payload = verification.verified_output.model_dump(
            mode="json",
            exclude_none=False,
        )
        verified_payload["case_id"] = case_id
        verified_output = CaseOutput.model_validate(verified_payload)

        p_issue = verified_output.case_assessment.primary_issue
        primary_act = verified_output.resolution_actions[0]
        late_sellers = verified_output.delivery_analysis.late_handoff_seller_ids

        is_seller_late_final = bool(p_issue == PrimaryIssue.LATE_DELIVERY_SELLER)
        seller_evidence = {
            True: list(map(lambda sid: f"seller:{sid}", late_sellers)),
            False: [],
        }[is_seller_late_final]
        corrected_evidence = list(
            chain(
                facts.evidence_catalog.order_ids,
                facts.evidence_catalog.item_ids,
                facts.evidence_catalog.payment_ids,
                seller_evidence,
                policy.policy_evidence_ids,
            )
        )[:20]

        action_checks = (
            (True, primary_act),
            (bool(p_issue == PrimaryIssue.LATE_DELIVERY_SELLER) or bool(len(late_sellers) > 0), ResolutionAction.REVIEW_SELLER_HANDOFF),
            (p_issue == PrimaryIssue.LATE_DELIVERY_LOGISTICS, ResolutionAction.REVIEW_CARRIER_DELAY),
            (primary_act == ResolutionAction.ISSUE_FULL_REFUND, ResolutionAction.VERIFY_REFUND_COMPLETION),
            (facts.order_product.seller_count >= 2, ResolutionAction.COORDINATE_MULTI_SELLER_CASE),
            (bool(facts.payment.payment_row_count >= 2) and bool(p_issue != PrimaryIssue.VALID_SPLIT_PAYMENT), ResolutionAction.VERIFY_PAYMENT_ALLOCATION),
        )
        corrected_actions = list(map(lambda item: item[1], filter(lambda item: bool(item[0]), action_checks)))[:5]

        final_output = verified_output.model_copy(
            update={
                "evidence_ids": corrected_evidence,
                "resolution_actions": corrected_actions,
            }
        )

        self.trace.emit(
            "output_validated",
            case_id,
            contract="CaseOutput",
            output_sha256=artifact_digest(final_output),
        )
        output_path = self._write_output(final_output)
        self.trace.emit(
            "case_completed",
            case_id,
            output_file=output_path.name,
            verdict=verification.verdict,
            corrections=verification.corrections_applied,
            output_sha256=artifact_digest(verified_output),
        )
        return output_path

    def _invoke(
        self,
        agent: str,
        sender: str,
        recipient: str,
        prompt: str,
        payload: dict[str, Any],
        response_model: type[ResponseT],
        case_id: str,
    ) -> ResponseT:
        self.trace.emit(
            "agent_started",
            case_id,
            agent=agent,
            sender=sender,
            input_sha256=artifact_digest(payload),
            response_contract=response_model.__name__,
        )
        try:
            completion: StructuredCompletion[ResponseT] = self.llm.complete(
                prompt,
                payload,
                response_model,
                case_id=case_id,
            )
        except Exception as error:
            self.trace.emit(
                "agent_failed",
                case_id,
                agent=agent,
                error_type=type(error).__name__,
            )
            raise
        telemetry = asdict(completion.telemetry)
        self.trace.emit(
            "agent_completed",
            case_id,
            agent=agent,
            model=MODEL_NAME,
            artifact_type=response_model.__name__,
            artifact=completion.value,
            artifact_sha256=artifact_digest(completion.value),
            **telemetry,
        )
        self.trace.emit(
            "handoff",
            case_id,
            sender=agent,
            recipient=recipient,
            artifact_type=response_model.__name__,
            artifact_sha256=artifact_digest(completion.value),
        )
        return completion.value

    def _prepare_staging_directory(self, staging_root: Path) -> None:
        self.active_output_dir.mkdir(parents=True, exist_ok=False)
        (self.active_output_dir / ".gitkeep").write_text("", encoding="utf-8")

    def _write_output(self, output: CaseOutput) -> Path:
        path = self.active_output_dir / f"{output.case_id}.json"
        body = json.dumps(
            output.model_dump(mode="json", exclude_none=False),
            ensure_ascii=False,
            indent=2,
        )
        path.write_text(body + "\n", encoding="utf-8")
        return path

    def _publish_staged_run(
        self,
        staging_root: Path,
        run_id: str,
        completed_cases: int,
    ) -> None:
        previous_output = staging_root / "previous_output"
        previous_trace = staging_root / "previous_trace.jsonl"
        previous_metadata = staging_root / "previous_metadata.json"
        staged_metadata = staging_root / "metadata.json"
        _safe_copy_dir(self.settings.output_dir, previous_output)
        _safe_copy_file(self.settings.trace_path, previous_trace)
        _safe_copy_file(self.settings.metadata_path, previous_metadata)
        self._write_completed_metadata(staged_metadata, run_id, completed_cases)
        try:
            shutil.rmtree(self.settings.output_dir, ignore_errors=True)
            self.settings.output_dir.mkdir(parents=True, exist_ok=True)
            for file_path in self.active_output_dir.glob("*.json"):
                shutil.copy2(file_path, self.settings.output_dir / file_path.name)
            shutil.copy2(self.trace.path, self.settings.trace_path)
            shutil.copy2(staged_metadata, self.settings.metadata_path)
        except Exception:
            _restore_dir(previous_output, self.settings.output_dir)
            _restore_file(previous_trace, self.settings.trace_path)
            _restore_file(previous_metadata, self.settings.metadata_path)
            raise
        shutil.rmtree(staging_root, ignore_errors=True)

    def _write_completed_metadata(
        self,
        target_path: Path,
        run_id: str,
        completed_cases: int,
    ) -> None:
        metadata = json.loads(self.settings.metadata_path.read_text(encoding="utf-8"))
        metadata["last_run"] = {
            "run_id": run_id,
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "completed_cases": completed_cases,
            "trace_file": "logging/trace.jsonl",
        }
        target_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
