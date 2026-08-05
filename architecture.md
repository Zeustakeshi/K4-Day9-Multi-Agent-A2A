## EC_POLICY_V2 Multi-Agent Architecture

`e_commerce_agents.py` implements the complete pipeline. `DataStore` is the only component that reads CSV data and performs joins, sums, currency rounding, and timestamp arithmetic. It emits an evidence bundle for one claimed order; no agent may create database facts.

```text
input/EC_*.json
      |
      v
Coordinator Agent (case routing, LLM call)
      |
      +--> Customer Agent       (customer identity/history)
      +--> Order/Product Agent  (order/items/sellers/products/categories)
      +--> Payment Agent        (payment rows and reconciliation)
      +--> Delivery Agent       (delivery and seller handoff)
              |  parallel LLM handoffs
              v
        Policy Agent (EC_POLICY_V2 decision, LLM call)
              |
        Verifier Agent (schema/evidence review, LLM call)
              |
        deterministic schema builder -> output/EC_*.json
```

Every agent uses an OpenAI-compatible client. Groq and OpenRouter are configured from `.env`; model names are hardcoded in source and recorded in `logging/metadata.json`. All calls request JSON output and use temperature 0. API errors are captured in `logging/trace.jsonl`, while the batch continues. The final builder enforces the policy's exact numerical rules and output limits, so an LLM cannot introduce unsupported IDs or arithmetic.
