# Kiến trúc Multi-Agent — E-commerce Dispute Resolution

## 1. Sơ đồ luồng

```text
input/EC_xxx.json
        │
        ▼
 [Coordinator]  (src/coordinator.py)
   nhận case, đọc claimed_order_id, tra order gốc từ CSV
        │
        ├──▶ Customer Agent        (src/agents/customer_agent.py)
        ├──▶ Order & Product Agent (src/agents/order_product_agent.py)
        ├──▶ Payment Agent         (src/agents/payment_agent.py)
        ├──▶ Delivery Agent        (src/agents/delivery_agent.py)
        │
        ▼ (Coordinator gộp evidence từ 4 agent trên)
   Policy Agent   (src/agents/policy_agent.py)
        │
        ▼
   Verifier Agent (src/agents/verifier_agent.py)
        │
        ▼
output/EC_xxx.json + logging/trace.jsonl
```

## 2. Vai trò từng agent

| Agent | Vai trò | Nguồn dữ liệu truy cập | Output bàn giao |
|---|---|---|---|
| **Coordinator** | Điều phối toàn bộ case, gộp evidence từ 4 agent domain, gọi Policy Agent, gọi Verifier Agent, ghi file output. Không tự suy luận nghiệp vụ. | `input/*.json`, kết quả của các agent con | `output/EC_xxx.json` |
| **Customer Agent** | Xác định `customer_unique_id`, liệt kê `related_order_ids` (tối đa 5) từ các order khác cùng khách. | `orders.csv`, `customers.csv` | `customer_context` |
| **Order & Product Agent** | Lấy item, seller, product, category của order. | `order_items.csv`, `sellers.csv`, `products.csv`, `product_category_name_translation.csv` | items, seller_ids, product_ids, category_names |
| **Payment Agent** | Đối soát tổng payment với tổng item + freight theo công thức `EC_POLICY_V2`. | `order_payments.csv` + items từ Order & Product Agent | `payment_reconciliation` |
| **Delivery Agent** | Tính `delivery_variance_hours` và `handoff_variance_hours` theo từng seller. | `orders.csv` (timestamp), items (shipping_limit_date) | `delivery_analysis` |
| **Policy Agent** | Áp `EC_POLICY_V2` theo đúng thứ tự ưu tiên: xác định primary/secondary issue, root cause, responsible party, refund, actions. | Evidence tổng hợp từ 4 agent trên | `case_assessment`, `root_cause_analysis`, `financial_resolution`, `resolution_actions` |
| **Verifier Agent** | Kiểm tra giới hạn mảng, khoảng giá trị `confidence`, evidence ID có thực sự tồn tại trong dữ liệu đã truy xuất, `case_status` hợp lệ. | Output nháp từ Coordinator | `is_valid`, danh sách issue (nếu có) |

## 3. Ranh giới xác định (deterministic) và LLM

- **Tính toán số học và áp luật nghiệp vụ (`src/calculations.py`, `src/policy.py`, `src/evidence.py`, `src/verifier.py`) hoàn toàn deterministic** — không giao cho LLM, vì model ≤10B suy luận số học/thứ tự ưu tiên không đáng tin cậy. Các hàm này chạy giống nhau cho toàn bộ 50 case, không hardcode theo từng case.
- **Mỗi agent vẫn có đúng 1 lời gọi LLM thật** (Groq, `llama-3.1-8b-instant`, 8B tham số) để sinh phần diễn giải ngôn ngữ tự nhiên (rationale/summary) dựa trên evidence đã tính — thể hiện handoff và lý giải giữa các agent, đồng thời đảm bảo yêu cầu "không mock". Toàn bộ lời gọi được ghi vào `logging/trace.jsonl`.
- Quyết định cấu trúc cuối cùng (primary_issue, refund, root cause...) lấy từ engine xác định để đảm bảo tính tái lập (reproducible) qua nhiều lần chạy.

## 4. Quyền truy cập dữ liệu

Tất cả agent dùng chung một `DataStore` (src/data_layer.py) load 9 CSV một lần khi khởi động; mỗi agent chỉ gọi các hàm truy vấn liên quan đến domain của mình (Customer Agent không đọc payment, Payment Agent không đọc customer...), Coordinator là nơi duy nhất tổng hợp evidence liên domain.

## 5. Model và ràng buộc tham số

Toàn bộ 6 agent dùng chung 1 model `llama-3.1-8b-instant` (8B parameters, provider Groq) qua 1 API key — thoả ràng buộc "mỗi agent ≤10B parameter" vì ràng buộc áp dụng theo model dùng trong từng lời gọi, không theo số lượng key/account. Chi tiết xem `logging/metadata.json`.
