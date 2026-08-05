# Architecture

`run_all.py` loads the nine Olist CSVs once through domain repositories and processes each input case.

```text
Coordinator
  -> Customer (orders/customers)
  -> OrderProduct (orders/items/products/sellers/translation)
  -> Payment (payments only)
  -> Delivery (order facts + item handoff)
  -> Policy (facts only, EC_POLICY_V2)
  -> Verifier (schema, caps, evidence, money/status hard gate)
  -> output/EC_NNN.json
```

All handoffs use `shared.schemas.Handoff`. Numeric facts use `Decimal` until the final JSON boundary. CSV evidence is generated only from observed rows; policy evidence is restricted to the six documented root-cause codes. `shared.trace.Trace` writes a fresh `trace.jsonl` run containing `run_start`, `handoff`, `finding`, `verify`, `case_complete`, and `run_complete` events.

The model client is lazy and local (`Qwen/Qwen2.5-1.5B-Instruct`, Transformers/PyTorch). It is optional in `--no-llm` mode and is never authoritative for IDs, timestamps, arithmetic, evidence, or policy decisions.

Repository ownership:

- `OrdersRepository`, `CustomersRepository`, `ItemsRepository`, `ProductsRepository`, `SellersRepository`, `PaymentsRepository` own their respective CSV domains.
- Agents have narrow read access; PolicyAgent receives only handoff facts and does not read CSV.
