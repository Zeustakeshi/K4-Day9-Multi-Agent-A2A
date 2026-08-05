# Architecture — K4 Day 09 Multi-Agent E-commerce Dispute Resolution

## 1. Sơ đồ tổng thể

```
                         COORDINATOR (coordinator.py)
                    hạ tầng orchestrate — KHÔNG phải LLM
                                   │
                                   ▼  PHA 1
                    ┌──────────────────────────────┐
                    │   ORDER & PRODUCT AGENT (LLM) │
                    └──────────────────────────────┘
                                   │
              ┌────────────────────┼────────────────────┐  PHA 2 (song song)
              ▼                    ▼                    ▼
    ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
    │  CUSTOMER AGENT   │ │  PAYMENT AGENT    │ │  DELIVERY AGENT   │
    │       (LLM)       │ │       (LLM)       │ │       (LLM)       │
    └──────────────────┘ └──────────────────┘ └──────────────────┘
              └────────────────────┼────────────────────┘
                                   ▼  PHA 3 (fan-in)
                        ┌──────────────────────┐
                        │   POLICY AGENT (LLM)  │
                        └──────────────────────┘
                                   │
                                   ▼  PHA 4
                        ┌──────────────────────┐
                        │  VERIFIER AGENT (LLM) │
                        └──────────────────────┘
                                   │
                                   ▼
                  output/EC_XXX.json + trace.jsonl (append)
```

Toàn bộ 6 agent domain (Order & Product, Customer, Payment, Delivery, Policy,
Verifier) đều là LLM thật, gọi qua OpenRouter (model dùng chung
`inclusionai/ling-3.0-flash:free`, khai báo cứng trong `common/llm_client.py`).
Coordinator KHÔNG phải agent LLM — chỉ orchestrate thứ tự pha, cắt lọc dữ liệu
thô, gọi API, parse output, ghi trace + file kết quả.

## 2. Vai trò & quyền truy cập dữ liệu từng agent

| Agent | Pha | Input (dữ liệu thô, không tính sẵn) | Tự làm (LLM) | Output cho |
|---|---|---|---|---|
| Order & Product | 1 | `orders.csv`, `order_items.csv`, `sellers.csv`, `products.csv`, `product_category_name_translation.csv` — lọc theo `order_id` | Chuẩn hoá items/sellers/products/categories, tính flag multi_item/multi_seller/multiple_categories | Customer, Payment, Delivery, Policy, Verifier |
| Customer | 2 | `customers.csv` (current + cùng `customer_unique_id`), `orders.csv` liên quan | Xác định customer_unique_id, lọc + sort related_order_ids, xác định repeat_customer | Policy, Verifier |
| Payment | 2 | `order_payments.csv` theo order_id + `items[]` từ Order & Product | Cộng tổng payment/item/freight, tính difference, reconciled, split_payment | Policy, Verifier |
| Delivery | 2 | output thô Order & Product (timestamps, items, sellers) | Tính delivery_variance_hours, handoff_variance_hours theo từng seller riêng biệt, late_handoff | Policy, Verifier |
| Policy | 3 | Output đầy đủ 4 agent trên (hồ sơ điều tra) | Áp bảng luật `EC_POLICY_V2`: primary_issue, secondary_issues, responsible_parties, refund, actions, evidence_ids | Verifier |
| Verifier | 4 | Dữ liệu thô gốc đã cấp cho 4 agent domain + output đầy đủ 4 agent đó (`investigation_dossier`) + output Policy Agent | Đối chiếu evidence_id với dữ liệu gốc, cắt giới hạn mảng, làm tròn, sửa thứ tự, ráp JSON schema cuối cùng | Coordinator (ghi file) |

## 3. Luồng handoff dữ liệu

1. Coordinator đọc `input/EC_XXX.json`, lấy `claimed_order_id`.
2. `common/data_loader.py` cắt lọc CSV → JSON thô cho Order & Product Agent (PHA 1).
3. Output PHA 1 được coordinator truyền nguyên văn làm input cho Payment Agent
   (`items[]`) và Delivery Agent (timestamps + items + sellers); Customer Agent
   nhận dữ liệu customer/orders độc lập từ data_loader. 3 agent này chạy song song
   (`ThreadPoolExecutor`, PHA 2).
4. Coordinator gộp output PHA 1 + PHA 2 thành 1 "hồ sơ điều tra" JSON, gửi cho
   Policy Agent (PHA 3, fan-in).
5. Coordinator gửi cho Verifier Agent (PHA 4): dữ liệu thô gốc (đã cấp cho Order &
   Product/Customer/Payment Agent), hồ sơ điều tra đầy đủ (`investigation_dossier`),
   và output Policy Agent — để Verifier vừa đối chiếu chống hallucination, vừa ráp
   JSON schema cuối cùng theo mapping tường minh trong system prompt của nó.
6. Output cuối cùng của Verifier Agent được ghi thẳng ra `output/EC_XXX.json`
   (không qua bước code tính toán/sửa nghiệp vụ nào thêm).
7. Mỗi bước gọi agent ghi 1 dòng vào `trace.jsonl`.

## 4. Ranh giới hạ tầng vs agent LLM

Code Python (`common/data_loader.py`, `common/llm_client.py`, `common/schema.py`,
`coordinator.py`) CHỈ làm 4 việc: đọc/cắt CSV thô, gọi OpenRouter (retry/timeout),
parse JSON trả về, ghi trace + file output. Không có `sum()`, so sánh `datetime`,
hay if/elif áp luật nghiệp vụ nào trong các file này (được test tự động ở
`tests/test_data_loader.py::test_data_loader_has_no_business_logic` và
`tests/test_submission_package.py::test_no_hidden_business_logic_in_infra_code`).

Cơ chế an toàn vận hành (retry tối đa 2 lần/agent trong `common/llm_client.py`,
fallback skeleton output khi 1 agent lỗi hẳn sau retry trong `coordinator.py`) là
xử lý uptime/reliability, không phải business logic — mọi case fallback đều được
gắn cờ `_pipeline_flag` trong file output và `status != "OK"` kèm `error` trong
`trace.jsonl` để biết cần review tay.

## 5. Quyết định thiết kế đáng chú ý

- **Input Verifier Agent mở rộng hơn mô tả gốc trong `02_AGENT_PROMPTS.md`**: tài
  liệu gốc chỉ liệt kê `raw_order_data`/`raw_customer_data`/`raw_payment_data`/
  `policy_agent_output`, nhưng với dữ liệu đó, Verifier không đủ để tự ráp các field
  đã được LLM khác tính toán trước (vd `delivery_variance_hours`,
  `payment_reconciliation`, `related_order_ids`). Coordinator vì vậy cấp thêm
  `investigation_dossier` (output đầy đủ 4 agent domain — chính là hồ sơ đã đưa cho
  Policy Agent) để Verifier lấy lại các con số đó khi ráp JSON cuối, đồng thời vẫn
  đối chiếu chống hallucination với dữ liệu CSV gốc. System prompt của Verifier
  (`agents/prompts/verifier_agent.md`) đã được bổ sung mapping tường minh cho từng
  field final schema lấy từ nguồn nào.
- **`response_format: json_object` không được provider hiện tại (Novita, hosting
  `inclusionai/ling-3.0-flash:free`) hỗ trợ** — `common/llm_client.py` tự phát hiện
  lỗi 400 "does not support feature: structured-outputs" và tắt `response_format`
  cho các lần gọi tiếp theo, dựa vào fallback trích JSON bằng regex khi cần.
- **`LLM_MAX_TOKENS` nâng từ 1500 (giá trị mặc định ban đầu trong `.env.example`)
  lên 6000**: model là reasoning model (trả cả `reasoning` lẫn `content`), với
  1500 token phần lớn ngân sách bị chiếm bởi reasoning khiến `content` rỗng.
