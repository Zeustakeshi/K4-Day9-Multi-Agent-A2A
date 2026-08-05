# Kiến trúc hiện tại của dự án

## 1. Tổng quan

Repo hiện tại triển khai một pipeline fixed-flow, không có routing điều kiện. Điểm vào chính của quá trình là [run_all.py](run_all.py), nó đọc toàn bộ file JSON trong [input](input), tạo một `CoordinatorAgent`, rồi xử lý từng case theo cùng một thứ tự cố định.

Về mặt kiến trúc, hệ thống hiện tại chia thành ba tầng rõ ràng:

1. Tầng orchestration
   - [run_all.py](run_all.py) điều khiển toàn bộ batch 50 case.
   - [agents/coordinator_agent.py](agents/coordinator_agent.py) là điểm nối trung tâm cho một case.

2. Tầng domain agents
   - [agents/customer_agent.py](agents/customer_agent.py): xác định `customer_unique_id` và các order liên quan.
   - [agents/order_product_agent.py](agents/order_product_agent.py): xác định order status, item, seller, product và category.
   - [agents/delivery_agent.py](agents/delivery_agent.py): tính delivery variance và late handoff seller.
   - [agents/payment_agent.py](agents/payment_agent.py): đối soát payment với item + freight.
   - [agents/policy_agent.py](agents/policy_agent.py): áp dụng policy `EC_POLICY_V2` lên facts đã thu thập.
   - [agents/verifier_agent.py](agents/verifier_agent.py): kiểm tra schema, evidence, refund và các giới hạn output trước khi ghi file.

3. Tầng dữ liệu và shared utilities
   - [services](services): repository và logic đọc dữ liệu từ Olist CSV, tính toán số liệu, viết output.
   - [shared](shared): schemas, evidence parser, constants và trace logger.
   - [src/ecommerce_a2a](src/ecommerce_a2a): package theo kiểu pipeline chuẩn hóa dùng Pydantic/structured output; đây là một implementation thứ hai trong repo, nhưng entrypoint đang dùng bởi repo này là [run_all.py](run_all.py) và `agents/*`.

## 2. Luồng xử lý thực tế của một case

```mermaid
flowchart LR
    A[input/EC_xxx.json] --> B[run_all.py]
    B --> C[CoordinatorAgent.handle_case]
    C --> D[CustomerAgent]
    D --> E[OrderProductAgent]
    E --> F[DeliveryAgent]
    F --> G[PaymentAgent]
    G --> H[PolicyAgent]
    H --> I[VerifierAgent]
    I --> J[write_case_output -> output/EC_xxx.json]

    C -. trace .-> K[TraceLogger / trace.jsonl]
    D -. trace .-> K
    E -. trace .-> K
    F -. trace .-> K
    G -. trace .-> K
    H -. trace .-> K
    I -. trace .-> K
```

Lưu ý quan trọng:

- Không có “8 lượt LLM hoàn toàn độc lập” như mô tả cũ.
- Trong implementation hiện hành, phần lớn facts được suy ra bằng code deterministic từ CSV + repository.
- `CoordinatorAgent` có thể gọi một local LLM tùy chọn để phân loại intent của customer message, nhưng thành phần này không thay thế các agent nghiệp vụ và không quyết định số liệu cuối cùng.

## 3. Mô hình AI và runtime hiện tại

Theo code hiện tại, cấu hình model thực tế của pipeline root là:

- Model: `Qwen/Qwen2.5-1.5B-Instruct`
- Parameter size: 1.54B
- Framework: `transformers`
- Runtime: local inference

File cấu hình quan trọng:

- [shared/constants.py](shared/constants.py): định nghĩa chuẩn model, policy, giới hạn output.
- [services/model_client.py](services/model_client.py): lazy local model client để sinh intent hoặc mô tả ngắn trong trace.

Mặt khác, trong [src/ecommerce_a2a/config.py](src/ecommerce_a2a/config.py) vẫn có một cấu hình OpenRouter dùng cho package `src/ecommerce_a2a/`. Đây là phần reference implementation, không phải path chạy mặc định của `run_all.py`.

## 4. Tầng dữ liệu

Tầng dữ liệu đọc các bảng Olist quan trọng thông qua các repository trong [services](services):

- `customer_repository.py`: customer và lịch sử `customer_unique_id`
- `order_repository.py`: order metadata, timestamps, order status
- `item_repository.py`: order items, seller, shipping limit
- `product_repository.py`: product/category mapping
- `payment_repository.py`: payment rows và tổng payment
- `delivery_analysis.py`: tính `delivery_variance_hours` và `seller_handoff_analysis`

Các bước tính toán chủ yếu là deterministic:

- join order -> customer
- join order -> items -> products/sellers
- join order -> payment rows
- tổng `item_total_brl`, `freight_total_brl`, `payment_total_brl`
- tính `difference_brl`
- tính `delivery_variance_hours`
- xác định `late_handoff_seller_ids`
- chuẩn hóa dữ liệu và kiểm tra lại bằng verifier

## 5. Vai trò từng agent hiện tại

| Agent             | Chức năng                                                           | Truy cập dữ liệu                                               |
| ----------------- | ------------------------------------------------------------------- | -------------------------------------------------------------- |
| CoordinatorAgent  | Điều phối toàn bộ pipeline một case và tổng hợp output cuối cùng    | Input case + kết quả từ các agent con                          |
| CustomerAgent     | Tạo identity khách hàng và danh sách order liên quan                | `customers.csv`, `orders.csv`                                  |
| OrderProductAgent | Xác định trạng thái order, item, seller, product, category          | `orders.csv`, `order_items.csv`, `products.csv`, `sellers.csv` |
| DeliveryAgent     | Đánh giá trễ giao và handoff seller                                 | `orders.csv`, `order_items.csv`                                |
| PaymentAgent      | Đối soát payment với tổng item + freight                            | `order_payments.csv`                                           |
| PolicyAgent       | Áp dụng `EC_POLICY_V2` để chọn primary issue, refund và action      | Facts đã được normalize từ các agent trước                     |
| VerifierAgent     | Kiểm tra schema, evidence ID, refund, giới hạn array và consistency | Output draft + repository dữ liệu                              |

## 6. Mối quan hệ handoff

Một case chạy trong pipeline theo thứ tự sau:

1. `CoordinatorAgent` đọc `claimed_order_id`
2. `CustomerAgent` trả về `customer_unique_id` và các order liên quan
3. `OrderProductAgent` trả về `order_status`, item, seller, product/category context
4. `DeliveryAgent` trả về các timestamp và variance
5. `PaymentAgent` trả về `payment_total_brl`, `payment_ids`, `reconciled`
6. `PolicyAgent` quyết định primary issue, secondary issues, root cause và action
7. `VerifierAgent` đánh giá output draft, nếu vi phạm thì reject và chặn ghi file

Không có nhánh điều kiện trong luồng xử lý chính. Mỗi case đi qua cùng một đường cố định.

## 7. Trace và output

- [run_all.py](run_all.py) dùng [`TraceLogger`](shared/trace.py) để thực hiện logging theo JSONL.
- `trace.jsonl` ở root repo chứa snapshot của chạy mới nhất, được viết theo mode overwrite, không append.
- Output cuối cùng được viết bởi [services/output_writer.py](services/output_writer.py) dưới [output](output) với tên `EC_xxx.json` tương ứng.
- [shared/schemas.py](shared/schemas.py) là nơi định nghĩa schema output chính.

## 8. Kết luận kiến trúc

Kiến trúc hiện tại của repo là một pipeline “fixed-flow multi-agent” kiểu rule-driven:

- `CoordinatorAgent` làm orchestrator.
- Các agent nghiệp vụ đọc dữ liệu từ repositories và trả về structured facts.
- `PolicyAgent` quyết định issue và refund theo `EC_POLICY_V2`.
- `VerifierAgent` là layer kiểm tra cuối cùng trước khi ghi JSON.
- LLM hiện chỉ là một công cụ bổ trợ, không phải trung tâm của toàn bộ quyết định.

Điều này khác với tài liệu cũ mô tả một pipeline “8 agent LLM” hoàn toàn; nội dung trên đây đã được cập nhật để phản ánh implementation thực tế của repo hiện hành.
