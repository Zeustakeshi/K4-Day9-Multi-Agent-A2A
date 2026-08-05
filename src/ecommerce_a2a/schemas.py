"""Pydantic contracts shared by facts, agents, trace and final output."""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


CaseId = Annotated[
    str,
    Field(pattern=r"^EC_(?:00[1-9]|0[1-4][0-9]|050)$"),
]
Hex32Id = Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
TimestampText = Annotated[
    str,
    Field(pattern=r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$"),
]
AffectedRowId = Annotated[
    str,
    Field(pattern=r"^[0-9a-f]{32}:[1-9][0-9]*$"),
]
EvidenceId = Annotated[
    str,
    Field(
        pattern=(
            r"^(?:order:[0-9a-f]{32}|"
            r"item:[0-9a-f]{32}:[1-9][0-9]*|"
            r"payment:[0-9a-f]{32}:[1-9][0-9]*|"
            r"seller:[0-9a-f]{32}|"
            r"policy:(?:SELLER_HANDOFF_AFTER_LIMIT|"
            r"CARRIER_DELIVERED_AFTER_ESTIMATE|"
            r"ORDER_CANCELED_AFTER_PAYMENT|"
            r"ORDER_UNAVAILABLE_AFTER_PAYMENT|"
            r"MULTIPLE_PAYMENTS_RECONCILED|"
            r"DELIVERY_WITHIN_ESTIMATE))$"
        )
    ),
]
PolicyEvidenceId = Annotated[
    str,
    Field(
        pattern=(
            r"^policy:(?:SELLER_HANDOFF_AFTER_LIMIT|"
            r"CARRIER_DELIVERED_AFTER_ESTIMATE|"
            r"ORDER_CANCELED_AFTER_PAYMENT|"
            r"ORDER_UNAVAILABLE_AFTER_PAYMENT|"
            r"MULTIPLE_PAYMENTS_RECONCILED|"
            r"DELIVERY_WITHIN_ESTIMATE)$"
        )
    ),
]
PartyId = Annotated[
    str,
    Field(pattern=r"^(?:[0-9a-f]{32}|OLIST_PLATFORM|LOGISTICS_PROVIDER)$"),
]
NonEmptyText = Annotated[str, Field(min_length=1)]
AuditText = Annotated[str, Field(min_length=1, max_length=500)]
NonNegativeNumber = Annotated[float, Field(ge=0)]
PositiveInt = Annotated[int, Field(ge=1)]
RankInt = Annotated[int, Field(ge=1, le=3)]
Confidence = Annotated[float, Field(ge=0, le=1)]


class PrimaryIssue(StrEnum):
    CANCELED_ORDER_PAID = "canceled_order_paid"
    UNAVAILABLE_ORDER_PAID = "unavailable_order_paid"
    LATE_DELIVERY_SELLER = "late_delivery_seller"
    LATE_DELIVERY_LOGISTICS = "late_delivery_logistics"
    VALID_SPLIT_PAYMENT = "valid_split_payment"
    UNSUPPORTED_LATE_CLAIM = "unsupported_late_claim"


class SecondaryIssue(StrEnum):
    MULTI_ITEM_ORDER = "multi_item_order"
    MULTI_SELLER_ORDER = "multi_seller_order"
    SPLIT_PAYMENT = "split_payment"
    REPEAT_CUSTOMER = "repeat_customer"
    MULTIPLE_CATEGORIES = "multiple_categories"


class CaseStatus(StrEnum):
    ACTION_REQUIRED = "action_required"
    NO_ACTION = "no_action"


class RootCauseCode(StrEnum):
    SELLER_HANDOFF_AFTER_LIMIT = "SELLER_HANDOFF_AFTER_LIMIT"
    CARRIER_DELIVERED_AFTER_ESTIMATE = "CARRIER_DELIVERED_AFTER_ESTIMATE"
    ORDER_CANCELED_AFTER_PAYMENT = "ORDER_CANCELED_AFTER_PAYMENT"
    ORDER_UNAVAILABLE_AFTER_PAYMENT = "ORDER_UNAVAILABLE_AFTER_PAYMENT"
    MULTIPLE_PAYMENTS_RECONCILED = "MULTIPLE_PAYMENTS_RECONCILED"
    DELIVERY_WITHIN_ESTIMATE = "DELIVERY_WITHIN_ESTIMATE"


class PartyType(StrEnum):
    PLATFORM = "platform"
    SELLER = "seller"
    LOGISTICS_PROVIDER = "logistics_provider"


class ResolutionAction(StrEnum):
    ISSUE_FULL_REFUND = "issue_full_refund"
    REFUND_FREIGHT = "refund_freight"
    EXPLAIN_VALID_SPLIT_PAYMENT = "explain_valid_split_payment"
    REJECT_LATE_REFUND = "reject_late_refund"
    REVIEW_SELLER_HANDOFF = "review_seller_handoff"
    REVIEW_CARRIER_DELAY = "review_carrier_delay"
    VERIFY_REFUND_COMPLETION = "verify_refund_completion"
    COORDINATE_MULTI_SELLER_CASE = "coordinate_multi_seller_case"
    VERIFY_PAYMENT_ALLOCATION = "verify_payment_allocation"


class ObservedOrderStatus(StrEnum):
    DELIVERED = "delivered"
    CANCELED = "canceled"
    UNAVAILABLE = "unavailable"


class PaymentType(StrEnum):
    CREDIT_CARD = "credit_card"
    BOLETO = "boleto"
    VOUCHER = "voucher"
    DEBIT_CARD = "debit_card"
    NOT_DEFINED = "not_defined"


class CustomerRequest(ContractModel):
    language: Literal["vi"]
    message: NonEmptyText
    claimed_order_id: Hex32Id


class InvestigationScope(ContractModel):
    include_customer_history: bool
    include_product_context: bool


class CaseInput(ContractModel):
    case_id: CaseId
    customer_request: CustomerRequest
    investigation_scope: InvestigationScope
    policy_version: Literal["EC_POLICY_V2"]


class CaseAssessment(ContractModel):
    primary_issue: PrimaryIssue
    secondary_issues: Annotated[list[SecondaryIssue], Field(max_length=5)]
    case_status: CaseStatus
    confidence: Confidence


class AffectedEntities(ContractModel):
    order_ids: Annotated[list[Hex32Id], Field(min_length=1, max_length=5)]
    item_ids: Annotated[list[AffectedRowId], Field(max_length=5)]
    seller_ids: Annotated[list[Hex32Id], Field(max_length=3)]
    payment_ids: Annotated[list[AffectedRowId], Field(max_length=5)]


class CustomerContext(ContractModel):
    customer_unique_id: Hex32Id
    related_order_ids: Annotated[list[Hex32Id], Field(max_length=5)]


class ProductContext(ContractModel):
    product_ids: Annotated[list[Hex32Id], Field(max_length=5)]
    category_names: Annotated[list[NonEmptyText], Field(max_length=5)]


class SellerHandoffAnalysis(ContractModel):
    seller_id: Hex32Id
    shipping_limit_at: TimestampText | None
    handoff_variance_hours: float | None
    late_handoff: bool


class DeliveryAnalysis(ContractModel):
    delivered_at: TimestampText | None
    estimated_delivery_at: TimestampText | None
    carrier_handoff_at: TimestampText | None
    delivery_variance_hours: float | None
    seller_handoff_analysis: Annotated[
        list[SellerHandoffAnalysis],
        Field(max_length=3),
    ]
    late_handoff_seller_ids: Annotated[list[Hex32Id], Field(max_length=3)]


class PaymentReconciliation(ContractModel):
    currency: Literal["BRL"]
    item_total_brl: NonNegativeNumber
    freight_total_brl: NonNegativeNumber
    expected_total_brl: NonNegativeNumber | None
    payment_total_brl: NonNegativeNumber
    difference_brl: float | None
    reconciled: bool | None
    payment_types: Annotated[list[PaymentType], Field(max_length=5)]


class RankedCause(ContractModel):
    cause_code: RootCauseCode
    rank: RankInt


class ResponsibleParty(ContractModel):
    party_type: PartyType
    party_id: PartyId


class RootCauseAnalysis(ContractModel):
    ranked_causes: Annotated[list[RankedCause], Field(min_length=1, max_length=3)]
    responsible_parties: Annotated[list[ResponsibleParty], Field(max_length=3)]


class FinancialResolution(ContractModel):
    currency: Literal["BRL"]
    recommended_refund_brl: NonNegativeNumber


class CaseOutput(ContractModel):
    case_id: CaseId
    case_assessment: CaseAssessment
    affected_entities: AffectedEntities
    customer_context: CustomerContext
    product_context: ProductContext
    delivery_analysis: DeliveryAnalysis
    payment_reconciliation: PaymentReconciliation
    root_cause_analysis: RootCauseAnalysis
    evidence_ids: Annotated[list[EvidenceId], Field(min_length=1, max_length=20)]
    financial_resolution: FinancialResolution
    resolution_actions: Annotated[
        list[ResolutionAction],
        Field(min_length=1, max_length=5),
    ]


class RelatedOrderFact(ContractModel):
    order_id: Hex32Id
    order_status: NonEmptyText
    purchased_at: TimestampText | None


class CustomerFacts(ContractModel):
    customer_unique_id: Hex32Id
    related_order_ids: Annotated[list[Hex32Id], Field(max_length=5)]
    related_orders: Annotated[list[RelatedOrderFact], Field(max_length=5)]
    related_order_count: Annotated[int, Field(ge=0)]


class OrderFact(ContractModel):
    order_id: Hex32Id
    customer_id: Hex32Id
    order_status: ObservedOrderStatus
    purchased_at: TimestampText | None
    approved_at: TimestampText | None
    delivered_to_carrier_at: TimestampText | None
    delivered_to_customer_at: TimestampText | None
    estimated_delivery_at: TimestampText | None


class ItemFact(ContractModel):
    order_item_id: PositiveInt
    affected_item_id: AffectedRowId
    evidence_id: EvidenceId
    product_id: Hex32Id
    seller_id: Hex32Id
    category_name: NonEmptyText | None
    shipping_limit_at: TimestampText | None
    price_brl: NonNegativeNumber
    freight_brl: NonNegativeNumber


class OrderProductFacts(ContractModel):
    items: Annotated[list[ItemFact], Field(max_length=5)]
    item_ids: Annotated[list[AffectedRowId], Field(max_length=5)]
    seller_ids: Annotated[list[Hex32Id], Field(max_length=3)]
    product_ids: Annotated[list[Hex32Id], Field(max_length=5)]
    category_names: Annotated[list[NonEmptyText], Field(max_length=5)]
    item_row_count: Annotated[int, Field(ge=0)]
    seller_count: Annotated[int, Field(ge=0)]
    product_count: Annotated[int, Field(ge=0)]
    category_count: Annotated[int, Field(ge=0)]
    item_total_brl: NonNegativeNumber
    freight_total_brl: NonNegativeNumber
    expected_total_brl: NonNegativeNumber | None


class PaymentFact(ContractModel):
    payment_sequential: PositiveInt
    affected_payment_id: AffectedRowId
    evidence_id: EvidenceId
    payment_type: PaymentType
    payment_installments: Annotated[int, Field(ge=0)]
    payment_value_brl: NonNegativeNumber


class PaymentFacts(ContractModel):
    payments: Annotated[list[PaymentFact], Field(max_length=5)]
    payment_ids: Annotated[list[AffectedRowId], Field(max_length=5)]
    payment_types: Annotated[list[PaymentType], Field(max_length=5)]
    payment_row_count: Annotated[int, Field(ge=0)]
    payment_total_brl: NonNegativeNumber
    difference_brl: float | None
    reconciliation_tolerance_brl: Literal[0.1]


class SellerHandoffFact(ContractModel):
    seller_id: Hex32Id
    earliest_shipping_limit_at: TimestampText | None
    carrier_handoff_at: TimestampText | None
    handoff_variance_hours: float | None


class DeliveryFacts(ContractModel):
    delivered_at: TimestampText | None
    estimated_delivery_at: TimestampText | None
    carrier_handoff_at: TimestampText | None
    delivery_variance_hours: float | None
    seller_handoffs: Annotated[list[SellerHandoffFact], Field(max_length=3)]


class EvidenceCatalog(ContractModel):
    order_ids: Annotated[list[EvidenceId], Field(max_length=5)]
    item_ids: Annotated[list[EvidenceId], Field(max_length=5)]
    payment_ids: Annotated[list[EvidenceId], Field(max_length=5)]
    seller_ids: Annotated[list[EvidenceId], Field(max_length=3)]
    policy_ids: Annotated[list[EvidenceId], Field(max_length=6)]


class CaseFacts(ContractModel):
    case_input: CaseInput
    order: OrderFact
    customer: CustomerFacts
    order_product: OrderProductFacts
    payment: PaymentFacts
    delivery: DeliveryFacts
    evidence_catalog: EvidenceCatalog


class InvestigationPlan(ContractModel):
    case_id: CaseId
    customer_assignment: AuditText
    order_product_assignment: AuditText
    payment_assignment: AuditText
    delivery_assignment: AuditText
    policy_constraints: Annotated[list[AuditText], Field(min_length=1, max_length=10)]


class CustomerFinding(ContractModel):
    case_id: CaseId
    customer_context: CustomerContext
    repeat_customer: bool
    summary: AuditText


class OrderProductFinding(ContractModel):
    case_id: CaseId
    order_status: ObservedOrderStatus
    affected_order_ids: Annotated[list[Hex32Id], Field(min_length=1, max_length=5)]
    affected_item_ids: Annotated[list[AffectedRowId], Field(max_length=5)]
    affected_seller_ids: Annotated[list[Hex32Id], Field(max_length=3)]
    product_context: ProductContext
    multi_item_order: bool
    multi_seller_order: bool
    multiple_categories: bool
    summary: AuditText


class PaymentFinding(ContractModel):
    case_id: CaseId
    affected_payment_ids: Annotated[list[AffectedRowId], Field(max_length=5)]
    split_payment: bool
    reconciliation: PaymentReconciliation
    summary: AuditText


class DeliveryFinding(ContractModel):
    case_id: CaseId
    delivered_late: bool | None
    analysis: DeliveryAnalysis
    summary: AuditText


class DomainInvestigationFinding(ContractModel):
    case_id: CaseId
    customer_finding: CustomerFinding
    order_product_finding: OrderProductFinding
    payment_finding: PaymentFinding
    delivery_finding: DeliveryFinding
    summary: AuditText


class PolicyDecision(ContractModel):
    case_id: CaseId
    case_assessment: CaseAssessment
    root_cause_analysis: RootCauseAnalysis
    financial_resolution: FinancialResolution
    resolution_actions: Annotated[
        list[ResolutionAction],
        Field(min_length=1, max_length=5),
    ]
    policy_evidence_ids: Annotated[
        list[PolicyEvidenceId],
        Field(min_length=1, max_length=1),
    ]
    summary: AuditText


class VerificationVerdict(StrEnum):
    APPROVED = "approved"
    CORRECTED = "corrected"


class VerificationCode(StrEnum):
    SCHEMA_ERROR = "schema_error"
    ID_MISMATCH = "id_mismatch"
    EVIDENCE_MISMATCH = "evidence_mismatch"
    MONEY_MISMATCH = "money_mismatch"
    NULL_HANDLING_ERROR = "null_handling_error"
    ORDERING_ERROR = "ordering_error"
    POLICY_ERROR = "policy_error"
    ARRAY_LIMIT_ERROR = "array_limit_error"


class VerificationIssue(ContractModel):
    code: VerificationCode
    field_path: AuditText
    message: AuditText


class VerificationResult(ContractModel):
    case_id: CaseId
    verdict: VerificationVerdict
    issues: Annotated[list[VerificationIssue], Field(max_length=20)]
    corrections_applied: Annotated[list[AuditText], Field(max_length=20)]
    verified_output: CaseOutput
