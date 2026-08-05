# Kiến trúc hệ thống

## 1. Tổng quan

Hệ thống xử lý tuần tự 50 case bằng fixed-flow multi-agent. Mọi case đều đi qua đúng
8 lượt agent logic; không có conditional routing. Retry ở transport hoặc structured
validation có thể tạo thêm HTTP request mà không thay đổi luồng agent.

```mermaid
flowchart TD
    CSV[("6 Olist CSV liên quan")] --> FB["Data layer / Fact Builder"]
    IN["input/EC_xxx.json"] --> FB

    FB --> C1["1. Coordinator Agent<br/>Lập kế hoạch"]
    C1 --> CUS["2. Customer Agent"]
    CUS --> OP["3. Order & Product Agent"]
    OP --> PAY["4. Payment Agent"]
    PAY --> DEL["5. Delivery Agent"]
    DEL --> POL["6. Policy Agent"]
    POL --> C2["7. Coordinator Agent<br/>Tổng hợp bản nháp"]
    C2 --> VER["8. Verifier Agent<br/>Kiểm tra và hiệu chỉnh"]
    VER --> VAL["Pydantic validation"]
    VAL --> OUT["output/EC_xxx.json"]

    C1 -. handoff .-> TRACE[("logging/trace.jsonl")]
    CUS -. handoff .-> TRACE
    OP -. handoff .-> TRACE
    PAY -. handoff .-> TRACE
    DEL -. handoff .-> TRACE
    POL -. handoff .-> TRACE
    C2 -. handoff .-> TRACE
    VER -. handoff .-> TRACE
```

Model dùng chung cho tất cả agent:

- Provider: OpenRouter.
- Base URL: `https://openrouter.ai/api/v1`.
- Model: `openrouter/free`.
- Parameter size: 8.2B, đáp ứng giới hạn tối đa 10B.
- Runtime: cloud API.
- Output contract: Pydantic v2 và JSON Schema strict.

Mỗi agent là một lượt gọi LLM độc lập, có system prompt, dữ liệu được phép truy cập,
schema đầu ra và trace riêng. OpenRouter được yêu cầu chỉ chọn endpoint hỗ trợ toàn bộ
tham số; reasoning nội bộ được bật cho model nhưng bị loại khỏi response và trace.

## 2. Data layer

Data layer đọc sáu bảng cần thiết: orders, customers, order items, order payments,
products và sellers. Ba bảng reviews, geolocation và category translation không tạo
thêm bằng chứng cần thiết cho output nên không tham gia join. Category giữ nguyên tên
tiếng Bồ Đào Nha trong `olist_products_dataset.csv`.

Data layer chỉ làm các thao tác kiểm chứng được:

- join bằng khóa Olist, lọc theo claimed order và giữ thứ tự dòng nguồn;
- xác định lịch sử qua `customer_unique_id`;
- tính tổng item, freight, payment và difference;
- trừ timestamp để tạo delivery/handoff variance;
- chuẩn hóa `NaN` thành `null` và dựng catalog ID có thật.

Data layer không chọn issue, responsible party, refund hoặc action. Những quyết định
nghiệp vụ này nằm ở prompt và do LLM suy luận.

## 3. Vai trò và quyền truy cập

| Thành phần | Trách nhiệm | Quyền truy cập |
|---|---|---|
| Coordinator — planning | Lập assignment cố định cho bốn domain | Input và fact inventory; không đọc CSV trực tiếp |
| Customer Agent | Identity, lịch sử order, repeat customer | Customer và related-order facts |
| Order & Product Agent | Order, item, seller, product, category | Order và order-product facts |
| Payment Agent | Đối soát payment với item + freight | Payment facts, order-product totals và prior handoff |
| Delivery Agent | Phân tích delivery và seller handoff variance | Timestamp, shipping-limit facts và payment handoff |
| Policy Agent | Áp dụng `EC_POLICY_V2` theo priority | Bốn domain findings, facts và evidence catalog |
| Coordinator — synthesis | Ghép structured handoff thành `CaseOutput` | Toàn bộ findings; không tạo facts mới |
| Verifier Agent | Đối chiếu schema, policy, ID, tiền, null và ordering | Immutable facts, findings, decision và draft |
| Output writer | Ghi JSON đã được Pydantic validate | Chỉ nhận `verified_output`; không quyết định nghiệp vụ |

Verifier luôn trả một `verified_output` đầy đủ, kể cả khi draft không cần sửa. Pipeline
vì thế không cần rẽ nhánh giữa “ghi ngay” và “sửa rồi ghi”.

## 4. Handoff và structured output

Tám lượt gọi lần lượt trả:

1. `InvestigationPlan`
2. `CustomerFinding`
3. `OrderProductFinding`
4. `PaymentFinding`
5. `DeliveryFinding`
6. `PolicyDecision`
7. `CaseOutput`
8. `VerificationResult`, gồm audit issues, corrections và `verified_output`

Schema dùng enum cho taxonomy, root cause, party type, action và case status, đồng
thời ép giới hạn mảng theo README. Mọi field đều bắt buộc; dữ liệu thiếu hợp lệ được
biểu diễn bằng `null` hoặc mảng rỗng.

## 5. Không sử dụng nhánh điều kiện

Code nhóm viết trong `src/` và `tests/` không dùng `if`, `elif`, `else`, toán tử ba
ngôi, `match/case`, conditional comprehension hoặc conditional routing. Mọi case chạy
qua cùng fixed flow. Join, group, sum, phép trừ timestamp và chuẩn hóa null sử dụng
thao tác vector hóa. Pydantic chỉ kiểm tra shape/type/range/pattern, không thay thế
quyết định nghiệp vụ của LLM. AST test bảo vệ ràng buộc này.

## 6. Trace và audit

Trace batch mới được tạo rỗng trong thư mục staging. Chỉ sau khi đủ 50 output đã
validate, nó mới thay thế `logging/trace.jsonl`, vì vậy lỗi giữa batch không phá trace
thành công trước đó. Các event chính: `run_started`, `case_started`,
`agent_started`, `agent_completed`, `handoff`, `agent_failed`, `case_completed` và
`run_completed`.

Mọi event có `run_id`, sequence, UTC timestamp, case và event type. Event completion
thêm model, OpenRouter request ID, duration, token usage, structured artifact và
SHA-256; event handoff ghi sender, recipient, artifact type và hash. Audit text bị giới
hạn độ dài, và trace có lớp redaction cho key/header/secret. Trace không ghi
chain-of-thought, `.env`, raw prompt hoặc raw HTTP client.

## 7. Bảo mật

- `.env` chỉ chứa `OPENROUTER_API_KEY` và bị Git ignore.
- `.env.example` được commit với giá trị rỗng.
- Model name, parameter size, provider và base URL nằm trong source/metadata, không
  nằm trong `.env`.
- Key từng xuất hiện trong chat/log phải được revoke và thay bằng key mới trước khi
  chạy.
- ZIP chấm điểm chỉ chứa đúng 50 JSON trong `output/`; không chứa source, `.env`, trace
  hoặc metadata.
