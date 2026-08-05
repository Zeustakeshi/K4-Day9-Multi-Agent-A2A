# Format `trace.jsonl` và `metadata.json`

## 1. `trace.jsonl` — mỗi dòng là 1 JSON object, ghi APPEND sau mỗi agent hoàn thành

Không dùng nested array gộp cả batch — mỗi dòng độc lập, dễ grep/debug từng agent
từng case riêng lẻ. Ghi đè file khi bắt đầu 1 lượt chạy mới (không append lịch sử cũ,
theo đúng yêu cầu đề "không append, chỉ cần lượt chạy mới nhất").

Schema mỗi dòng — LƯU Ý: mọi agent đều gọi LLM nên `model_used` PHẢI luôn có giá trị
(không bao giờ `null`), kể cả Order & Product Agent, Customer Agent, Payment Agent,
Delivery Agent, Verifier Agent:

```json
{
    "case_id": "EC_002",
    "phase": 1,
    "agent": "order_product_agent",
    "timestamp": "2026-08-05T10:23:11Z",
    "input_received_from": "coordinator",
    "input_summary": { "order_id": "eb09635680fadffb33358e40b05c9029" },
    "data_provided": [
        "order_row",
        "order_items_rows",
        "sellers_rows",
        "products_rows",
        "category_translation_rows"
    ],
    "output_summary": {
        "item_count": 1,
        "seller_count": 1,
        "order_status": "delivered"
    },
    "output_handoff_to": ["customer_agent", "payment_agent", "delivery_agent"],
    "model_used": "inclusionai/ling-3.0-flash:free",
    "prompt_tokens": 540,
    "completion_tokens": 210,
    "status": "OK",
    "duration_ms": 890
}
```

Ví dụ dòng cho Policy Agent (có model_used, có thể có fallback):

```json
{
    "case_id": "EC_002",
    "phase": 3,
    "agent": "policy_agent",
    "timestamp": "2026-08-05T10:23:12Z",
    "input_received_from": [
        "order_product_agent",
        "customer_agent",
        "payment_agent",
        "delivery_agent"
    ],
    "output_summary": {
        "primary_issue": "late_delivery_seller",
        "secondary_issues": ["split_payment", "repeat_customer"]
    },
    "output_handoff_to": "verifier_agent",
    "model_used": "inclusionai/ling-3.0-flash:free",
    "prompt_tokens": 612,
    "completion_tokens": 187,
    "status": "OK",
    "duration_ms": 1340
}
```

Ví dụ dòng khi Policy Agent phải dùng fallback:

```json
{
    "case_id": "EC_017",
    "phase": 3,
    "agent": "policy_agent",
    "timestamp": "2026-08-05T10:24:05Z",
    "input_received_from": [
        "order_product_agent",
        "customer_agent",
        "payment_agent",
        "delivery_agent"
    ],
    "output_summary": { "primary_issue": "late_delivery_logistics" },
    "output_handoff_to": "verifier_agent",
    "model_used": "inclusionai/ling-3.0-flash:free",
    "status": "FALLBACK_USED",
    "error": "LLM trả JSON sai schema sau 2 lần thử, dùng deterministic_fallback_policy()",
    "duration_ms": 2210
}
```

## 2. `metadata.json` — đặt ở root repo

```json
{
    "team_repo_name": "<giữ nguyên tên repo nhóm, không đổi>",
    "submission_date": "2026-08-05",
    "framework": "Python 3.11, openai (Python SDK trỏ OpenRouter)",
    "runtime": "local, gọi model qua OpenRouter API cho toàn bộ 7 agent",
    "models": {
        "shared_model": {
            "name": "inclusionai/ling-3.0-flash:free",
            "provider": "OpenRouter",
            "temperature": 0.1,
            "notes": "Model dùng chung cho toàn bộ 7 agent trong pipeline. Mỗi agent có system prompt riêng biệt (xem .claude/docs/02_AGENT_PROMPTS.md), không có agent nào là code thuần — mọi lookup, đối chiếu, tính toán, và quyết định nghiệp vụ đều do LLM tự suy luận trong prompt. Code Python chỉ đóng vai trò hạ tầng: đọc CSV, cắt lọc dữ liệu thô, gọi API, ghi file."
        }
    },
    "agents": [
        {
            "name": "order_product_agent",
            "type": "domain_worker",
            "uses_llm": true,
            "model": "inclusionai/ling-3.0-flash:free"
        },
        {
            "name": "customer_agent",
            "type": "domain_worker",
            "uses_llm": true,
            "model": "inclusionai/ling-3.0-flash:free"
        },
        {
            "name": "payment_agent",
            "type": "domain_worker",
            "uses_llm": true,
            "model": "inclusionai/ling-3.0-flash:free"
        },
        {
            "name": "delivery_agent",
            "type": "domain_worker",
            "uses_llm": true,
            "model": "inclusionai/ling-3.0-flash:free"
        },
        {
            "name": "policy_agent",
            "type": "decision_maker",
            "uses_llm": true,
            "model": "inclusionai/ling-3.0-flash:free"
        },
        {
            "name": "verifier_agent",
            "type": "quality_gate",
            "uses_llm": true,
            "model": "inclusionai/ling-3.0-flash:free"
        }
    ]
}
```

Lưu ý: KHÔNG ghi API key vào metadata.json. Tên model PHẢI khai báo cứng trong code
(`common/llm_client.py` hoặc tương đương) theo đúng yêu cầu đề, không được chỉ để
trong `.env`. Coordinator (lớp orchestrate hạ tầng) không tính là 1 "agent" độc lập
trong bảng `agents` vì nó không gọi LLM — vai trò của nó chỉ là điều phối thứ tự pha
và gọi lần lượt các agent LLM ở trên.
