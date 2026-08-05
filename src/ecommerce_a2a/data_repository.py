"""Read Olist tables and build decision-neutral facts for every case."""

from functools import partial
import json
from pathlib import Path
from typing import Annotated

import pandas as pd
from pydantic import Field, TypeAdapter

from ecommerce_a2a.config import EXPECTED_CASE_COUNT
from ecommerce_a2a.schemas import (
    CaseFacts,
    CaseInput,
    CustomerFacts,
    DeliveryFacts,
    EvidenceCatalog,
    ItemFact,
    OrderFact,
    OrderProductFacts,
    PaymentFact,
    PaymentFacts,
    RelatedOrderFact,
    SellerHandoffFact,
)


CaseBatch = Annotated[
    tuple[CaseInput, ...],
    Field(min_length=EXPECTED_CASE_COUNT, max_length=EXPECTED_CASE_COUNT),
]
CASE_BATCH_ADAPTER = TypeAdapter(CaseBatch)
POLICY_EVIDENCE_IDS = (
    "policy:SELLER_HANDOFF_AFTER_LIMIT",
    "policy:CARRIER_DELIVERED_AFTER_ESTIMATE",
    "policy:ORDER_CANCELED_AFTER_PAYMENT",
    "policy:ORDER_UNAVAILABLE_AFTER_PAYMENT",
    "policy:MULTIPLE_PAYMENTS_RECONCILED",
    "policy:DELIVERY_WITHIN_ESTIMATE",
)


def _optional_text(value: object) -> str | None:
    series = pd.Series((value,), dtype="object")
    return series.where(series.notna(), None).iat[0]


def _optional_rounded(value: object) -> float | None:
    series = pd.Series((value,), dtype="Float64").round(2)
    return series.astype(object).where(series.notna(), None).iat[0]


def _hours_between(later: object, earlier: object) -> float | None:
    later_series = pd.to_datetime(pd.Series((later,)), errors="coerce")
    earlier_series = pd.to_datetime(pd.Series((earlier,)), errors="coerce")
    hours = later_series.sub(earlier_series).dt.total_seconds().div(3600)
    return _optional_rounded(hours.iat[0])


def _round_sum(series: pd.Series) -> float:
    return round(float(series.sum()), 2)


class OlistRepository:
    """Load source rows once and expose immutable, policy-neutral case facts."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.orders = self._read("olist_orders_dataset.csv")
        self.customers = self._read("olist_customers_dataset.csv")
        self.items = self._read("olist_order_items_dataset.csv")
        self.payments = self._read("olist_order_payments_dataset.csv")
        self.products = self._read("olist_products_dataset.csv")
        self.sellers = self._read("olist_sellers_dataset.csv")
        self.items["price"] = pd.to_numeric(self.items["price"])
        self.items["freight_value"] = pd.to_numeric(self.items["freight_value"])
        self.payments["payment_value"] = pd.to_numeric(self.payments["payment_value"])

    def _read(self, filename: str) -> pd.DataFrame:
        frame = pd.read_csv(self.data_dir / filename)
        return frame.assign(_source_row=range(len(frame)))

    @staticmethod
    def load_cases(input_dir: Path) -> tuple[CaseInput, ...]:
        paths = tuple(sorted(input_dir.glob("EC_*.json")))
        payloads = tuple(map(lambda path: json.loads(path.read_text(encoding="utf-8")), paths))
        return CASE_BATCH_ADAPTER.validate_python(payloads)

    def build_case_facts(self, case_input: CaseInput) -> CaseFacts:
        order_id = case_input.customer_request.claimed_order_id
        order_row = self.orders.loc[self.orders["order_id"].eq(order_id)].iloc[0]
        customer_row = self.customers.loc[
            self.customers["customer_id"].eq(order_row["customer_id"])
        ].iloc[0]
        item_rows = (
            self.items.loc[self.items["order_id"].eq(order_id)]
            .sort_values("_source_row", kind="stable")
            .merge(
                self.products.loc[:, ("product_id", "product_category_name")],
                on="product_id",
                how="left",
                sort=False,
            )
        )
        payment_rows = self.payments.loc[
            self.payments["order_id"].eq(order_id)
        ].sort_values("_source_row", kind="stable")
        order_fact = self._order_fact(order_row)
        customer_facts = self._customer_facts(order_id, customer_row)
        order_product_facts = self._order_product_facts(order_id, item_rows)
        payment_facts = self._payment_facts(
            order_id,
            payment_rows,
            order_product_facts.expected_total_brl,
        )
        delivery_facts = self._delivery_facts(order_row, item_rows)
        evidence_catalog = self._evidence_catalog(
            order_id,
            order_product_facts,
            payment_facts,
        )
        return CaseFacts(
            case_input=case_input,
            order=order_fact,
            customer=customer_facts,
            order_product=order_product_facts,
            payment=payment_facts,
            delivery=delivery_facts,
            evidence_catalog=evidence_catalog,
        )

    @staticmethod
    def _order_fact(row: pd.Series) -> OrderFact:
        return OrderFact(
            order_id=row["order_id"],
            customer_id=row["customer_id"],
            order_status=row["order_status"],
            purchased_at=_optional_text(row["order_purchase_timestamp"]),
            approved_at=_optional_text(row["order_approved_at"]),
            delivered_to_carrier_at=_optional_text(row["order_delivered_carrier_date"]),
            delivered_to_customer_at=_optional_text(row["order_delivered_customer_date"]),
            estimated_delivery_at=_optional_text(row["order_estimated_delivery_date"]),
        )

    def _customer_facts(self, order_id: str, customer_row: pd.Series) -> CustomerFacts:
        unique_id = customer_row["customer_unique_id"]
        customer_ids = self.customers.loc[
            self.customers["customer_unique_id"].eq(unique_id),
            "customer_id",
        ]
        all_related_rows = (
            self.orders.loc[
                self.orders["customer_id"].isin(customer_ids)
                & self.orders["order_id"].ne(order_id)
            ]
            .sort_values("_source_row", kind="stable")
        )
        related_rows = all_related_rows.head(5)
        related_orders = list(
            map(
                lambda row: RelatedOrderFact(
                    order_id=row["order_id"],
                    order_status=row["order_status"],
                    purchased_at=_optional_text(row["order_purchase_timestamp"]),
                ),
                related_rows.to_dict("records"),
            )
        )
        related_order_ids = list(related_rows["order_id"])
        return CustomerFacts(
            customer_unique_id=unique_id,
            related_order_ids=related_order_ids,
            related_orders=related_orders,
            related_order_count=len(all_related_rows),
        )

    @staticmethod
    def _item_fact(order_id: str, row: dict[str, object]) -> ItemFact:
        item_id = f"{order_id}:{int(row['order_item_id'])}"
        return ItemFact(
            order_item_id=int(row["order_item_id"]),
            affected_item_id=item_id,
            evidence_id=f"item:{item_id}",
            product_id=str(row["product_id"]),
            seller_id=str(row["seller_id"]),
            category_name=_optional_text(row["product_category_name"]),
            shipping_limit_at=_optional_text(row["shipping_limit_date"]),
            price_brl=round(float(row["price"]), 2),
            freight_brl=round(float(row["freight_value"]), 2),
        )

    @classmethod
    def _order_product_facts(
        cls,
        order_id: str,
        rows: pd.DataFrame,
    ) -> OrderProductFacts:
        item_facts = list(
            map(
                partial(cls._item_fact, order_id),
                rows.to_dict("records"),
            )
        )
        item_ids = list(map(lambda item: item.affected_item_id, item_facts))
        seller_ids = list(rows["seller_id"].dropna().drop_duplicates())
        product_ids = list(rows["product_id"].dropna().drop_duplicates())
        category_names = list(
            rows["product_category_name"].dropna().drop_duplicates()
        )
        item_total = _round_sum(rows["price"])
        freight_total = _round_sum(rows["freight_value"])
        expected_raw = rows["price"].add(rows["freight_value"]).sum(min_count=1)
        return OrderProductFacts(
            items=item_facts,
            item_ids=item_ids,
            seller_ids=seller_ids,
            product_ids=product_ids,
            category_names=category_names,
            item_row_count=len(rows),
            seller_count=len(seller_ids),
            product_count=len(product_ids),
            category_count=len(category_names),
            item_total_brl=item_total,
            freight_total_brl=freight_total,
            expected_total_brl=_optional_rounded(expected_raw),
        )

    @staticmethod
    def _payment_fact(order_id: str, row: dict[str, object]) -> PaymentFact:
        payment_id = f"{order_id}:{int(row['payment_sequential'])}"
        return PaymentFact(
            payment_sequential=int(row["payment_sequential"]),
            affected_payment_id=payment_id,
            evidence_id=f"payment:{payment_id}",
            payment_type=str(row["payment_type"]),
            payment_installments=int(row["payment_installments"]),
            payment_value_brl=round(float(row["payment_value"]), 2),
        )

    @classmethod
    def _payment_facts(
        cls,
        order_id: str,
        rows: pd.DataFrame,
        expected_total: float | None,
    ) -> PaymentFacts:
        payment_facts = list(
            map(
                partial(cls._payment_fact, order_id),
                rows.to_dict("records"),
            )
        )
        payment_ids = list(map(lambda payment: payment.affected_payment_id, payment_facts))
        payment_types = list(rows["payment_type"].dropna().drop_duplicates())
        payment_total = _round_sum(rows["payment_value"])
        expected_series = pd.Series((expected_total,), dtype="Float64")
        difference = expected_series.rsub(payment_total).iat[0]
        return PaymentFacts(
            payments=payment_facts,
            payment_ids=payment_ids,
            payment_types=payment_types,
            payment_row_count=len(rows),
            payment_total_brl=payment_total,
            difference_brl=_optional_rounded(difference),
            reconciliation_tolerance_brl=0.1,
        )

    @staticmethod
    def _seller_handoff_fact(
        carrier_handoff: object,
        row: dict[str, object],
    ) -> SellerHandoffFact:
        shipping_limit = row["shipping_limit_date"]
        return SellerHandoffFact(
            seller_id=str(row["seller_id"]),
            earliest_shipping_limit_at=_optional_text(shipping_limit),
            carrier_handoff_at=_optional_text(carrier_handoff),
            handoff_variance_hours=_hours_between(carrier_handoff, shipping_limit),
        )

    @classmethod
    def _delivery_facts(
        cls,
        order_row: pd.Series,
        item_rows: pd.DataFrame,
    ) -> DeliveryFacts:
        delivered = order_row["order_delivered_customer_date"]
        estimated = order_row["order_estimated_delivery_date"]
        carrier = order_row["order_delivered_carrier_date"]
        seller_limits = (
            item_rows.groupby("seller_id", sort=False, as_index=False)["shipping_limit_date"]
            .min()
            .head(3)
        )
        seller_handoffs = list(
            map(
                partial(cls._seller_handoff_fact, carrier),
                seller_limits.to_dict("records"),
            )
        )
        return DeliveryFacts(
            delivered_at=_optional_text(delivered),
            estimated_delivery_at=_optional_text(estimated),
            carrier_handoff_at=_optional_text(carrier),
            delivery_variance_hours=_hours_between(delivered, estimated),
            seller_handoffs=seller_handoffs,
        )

    @staticmethod
    def _evidence_catalog(
        order_id: str,
        order_product: OrderProductFacts,
        payment: PaymentFacts,
    ) -> EvidenceCatalog:
        item_evidence = list(map(lambda item: item.evidence_id, order_product.items))
        payment_evidence = list(map(lambda item: item.evidence_id, payment.payments))
        seller_evidence = list(
            map(lambda seller_id: f"seller:{seller_id}", order_product.seller_ids)
        )
        return EvidenceCatalog(
            order_ids=[f"order:{order_id}"],
            item_ids=item_evidence,
            payment_ids=payment_evidence,
            seller_ids=seller_evidence,
            policy_ids=list(POLICY_EVIDENCE_IDS),
        )
