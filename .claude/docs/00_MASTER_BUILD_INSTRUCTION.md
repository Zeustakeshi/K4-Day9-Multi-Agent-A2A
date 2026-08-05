# MASTER BUILD INSTRUCTION — K4 Day 09 Multi-Agent E-commerce Dispute Resolution

## 0. Nguyên tắc cốt lõi — đọc kỹ trước khi code bất kỳ dòng nào

**Toàn bộ 7 agent trong hệ thống đều là LLM, mỗi agent có 1 system prompt riêng biệt
(xem `02_AGENT_PROMPTS.md`). Code Python KHÔNG được thực hiện bất kỳ phép tính, so
sánh, join, hay quyết định nghiệp vụ nào thay cho agent.**

Vai trò của code Python trong toàn hệ thống CHỈ LÀ HẠ TẦNG (infrastructure), giới hạn
đúng 4 việc sau, không hơn:

1. **Đọc CSV, cắt lọc đúng phần dữ liệu thô liên quan đến `order_id`/`customer_id`
   đang xử lý**, đóng gói thành JSON để đưa vào user prompt. Đây là bước "cấp nguyên
   liệu thô" — ví dụ: lọc đúng các dòng `order_items.csv` có `order_id` này, kèm mọi
   cột gốc (`price`, `freight_value`, `shipping_limit_date`...), rồi đưa nguyên vào
   JSON. TUYỆT ĐỐI KHÔNG được tự cộng tổng `price`, tự so sánh `shipping_limit_date`
   với ngày khác, hay tự tính bất kỳ giá trị suy luận nào trước khi đưa cho agent —
   việc đó là của agent.
2. **Gọi API OpenRouter** (model dùng chung `inclusionai/ling-3.0-flash:free` hoặc
   model khác đọc từ env, ≤10B), quản lý timeout/retry ở tầng hạ tầng (không phải bắt
   agent tự retry).
3. **Parse JSON agent trả về**, truyền nguyên văn sang agent kế tiếp làm 1 phần input
   (không sửa/tính lại bất kỳ giá trị nào trong đó).
4. **Ghi `trace.jsonl` và file `output/EC_XXX.json`** sau khi Verifier Agent (LLM)
   xác nhận kết quả hợp lệ.

Nếu trong lúc code, bạn thấy mình đang viết 1 hàm Python để `sum()`, so sánh datetime,
hay if/elif áp bảng luật nghiệp vụ — DỪNG LẠI, đó là dấu hiệu bạn đang code sai kiến
trúc. Việc đó phải nằm trong system prompt của agent tương ứng.

## 1. Kiến trúc tổng thể (bắt buộc theo đúng thứ tự pha)

```
COORDINATOR (hạ tầng, orchestrate — không phải agent LLM, chỉ là code điều phối)
  │
  ▼ PHA 1 — bắt buộc chạy trước, mọi agent domain khác phụ thuộc vào output của agent này
ORDER & PRODUCT AGENT (LLM — system prompt riêng)
  │
  ├──────────────┬──────────────────┐  PHA 2 — fan-out, 3 agent gọi song song
  ▼              ▼                  ▼
CUSTOMER AGENT  PAYMENT AGENT   DELIVERY AGENT
(LLM)           (LLM)           (LLM)
  │              │                  │
  └──────────────┴──────┬───────────┘
                         ▼  PHA 3 — fan-in, chờ đủ cả 3 nhánh trên hoàn tất
                   POLICY AGENT (LLM)
                         │
                         ▼  PHA 4
                   VERIFIER AGENT (LLM — nhận LẠI dữ liệu thô gốc + output Policy Agent
                                    để tự đối chiếu, không phải hàm code validate)
                         │
                         ▼
                   output/EC_XXX.json + append trace.jsonl
```

Lưu ý: "Coordinator" trong sơ đồ này KHÔNG phải là 1 agent LLM — nó là lớp orchestrate
hạ tầng (mục 0, việc 2-4). Điều này khác với 6 agent domain còn lại (Order&Product,
Customer, Payment, Delivery, Policy, Verifier) — 6 agent này BẮT BUỘC là LLM.

### Vì sao thứ tự pha này bắt buộc (không được đổi)

- Payment Agent cần dữ liệu thô `items[]` (giá, freight_value theo từng dòng) do Order
  & Product Agent đã trích xuất và trả về, để TỰ nó (bằng LLM) cộng tổng ra
  `expected_total_brl`. Delivery Agent cần dữ liệu thô `sellers[]` kèm
  `shipping_limit_date` từng seller từ Order & Product Agent, để TỰ nó tính
  `handoff_variance_hours` theo từng seller. Nếu không có Order & Product Agent chạy
  trước, Payment/Delivery Agent sẽ phải tự đọc lại CSV — trùng lặp và dễ lệch dữ liệu
  giữa 2 agent.
- Policy Agent phải nhận ĐỦ output của cả Customer, Payment, Delivery Agent (đóng vai
  trò như "hồ sơ điều tra đầy đủ" từ 3 bộ phận) mới được gọi.
- Verifier Agent chạy sau cùng, PHẢI nhận lại dữ liệu thô gốc (không chỉ output của
  Policy Agent) để tự mình (bằng LLM) đối chiếu: evidence_id Policy Agent đưa ra có
  thực sự khớp với dữ liệu thô ban đầu không, số liệu có đúng không, có hallucinate
  order_id/seller_id nào không tồn tại không.

## 2. Phân vai chi tiết từng agent — dữ liệu thô nào được cấp, KHÔNG phải kết quả tính sẵn

### 2.1. Order & Product Agent (LLM, PHA 1)

Hạ tầng code cấp cho agent (JSON thô, KHÔNG tính sẵn gì):

- Toàn bộ dòng `orders.csv` khớp `order_id` (nguyên văn mọi cột).
- Toàn bộ dòng `order_items.csv` khớp `order_id` (nguyên văn mọi cột, bao gồm
  `order_item_id`, `product_id`, `seller_id`, `price`, `freight_value`,
  `shipping_limit_date`).
- Toàn bộ dòng `sellers.csv` khớp các `seller_id` xuất hiện ở trên.
- Toàn bộ dòng `products.csv` khớp các `product_id` xuất hiện ở trên.
- Toàn bộ dòng `product_category_name_translation.csv` khớp category xuất hiện ở trên.

Agent (LLM) tự làm: xác định `order_status`, liệt kê `items[]`/`sellers[]`/
`products[]`/`categories[]` đã chuẩn hoá, tự tính flag `multi_item_order`,
`multi_seller_order`, `multiple_categories`. Agent tự xử lý case order không có item
(trả mảng rỗng, không raise lỗi).

Xem chi tiết system prompt ở `02_AGENT_PROMPTS.md` mục 2.1.

### 2.2. Customer Agent (LLM, PHA 2)

Hạ tầng code cấp: dòng `customers.csv` của order hiện tại, TOÀN BỘ dòng `customers.csv`
có cùng `customer_unique_id` (để agent tự tìm), và TOÀN BỘ dòng `orders.csv` có
`customer_id` nằm trong danh sách trên (để agent tự lọc ra related order, tự loại trừ
order hiện tại, tự sort theo `order_purchase_timestamp`).

Agent (LLM) tự làm: xác định `customer_unique_id`, tự lọc related_order_ids (loại trừ
order hiện tại), tự sort giảm dần theo thời gian mua, tự xác định `repeat_customer`.

### 2.3. Payment Agent (LLM, PHA 2)

Hạ tầng code cấp: toàn bộ dòng `order_payments.csv` khớp `order_id` (nguyên văn), CỘNG
THÊM nguyên văn `items[]` (output thô của Order & Product Agent ở Pha 1 — không phải
số đã tính sẵn).

Agent (LLM) tự làm: tự cộng tổng `payment_value` → `payment_total_brl`; tự cộng tổng
`price` + `freight_value` từ `items[]` → `expected_total_brl`; tự tính
`difference_brl` = `payment_total_brl - expected_total_brl`; tự xác định `reconciled`
(`abs(difference_brl) <= 0.10`); tự xác định `split_payment`; tự xử lý case
`items=[]` → `expected_total_brl/difference_brl/reconciled = null`.

### 2.4. Delivery Agent (LLM, PHA 2)

Hạ tầng code cấp: nguyên văn output thô của Order & Product Agent (order timestamps,
`items[]` kèm `shipping_limit_date`, `sellers[]`).

Agent (LLM) tự làm: tự tính `delivery_variance_hours` (so `order_delivered_customer_date`
với `order_estimated_delivery_date`, ra giờ, giữ dấu, làm tròn 2 chữ số; = null nếu
chưa giao). Với TỪNG seller, agent tự tìm `shipping_limit_date` SỚM NHẤT trong các item
của CHÍNH seller đó, tự tính `handoff_variance_hours` (so với
`order_delivered_carrier_date`), tự xác định `late_handoff` cho từng seller riêng biệt
— KHÔNG dùng mốc chung cho mọi seller. Tự tổng hợp `late_handoff_seller_ids`.

### 2.5. Policy Agent (LLM, PHA 3)

Hạ tầng code cấp: nguyên văn output của Order & Product Agent, Customer Agent, Payment
Agent, Delivery Agent (gộp thành 1 "hồ sơ điều tra" JSON).

Agent (LLM) tự làm: TOÀN BỘ việc áp dụng bảng luật `EC_POLICY_V2` — tự xác định
`primary_issue` theo đúng thứ tự ưu tiên 6 nhánh, tự xác định `secondary_issues` theo
thứ tự cố định 5 loại, tự xác định `responsible_parties`, tự xác định
`root_cause_analysis`, tự tính `recommended_refund_brl` (KHÔNG được cấp sẵn số này —
agent phải tự suy ra từ bảng luật: canceled/unavailable → payment*total_brl;
late_delivery*\* → freight_total_brl; valid_split_payment/unsupported_late_claim → 0),
tự xác định `case_status`, tự xác định `resolution_actions` theo đúng thứ tự + rule
loại trừ, tự build `evidence_ids` từ dữ liệu thô đã có trong hồ sơ.

Xem đầy đủ bảng luật, ví dụ chống lỗi thứ tự ưu tiên (case EC_002) ở
`02_AGENT_PROMPTS.md` mục 2.5.

### 2.6. Verifier Agent (LLM, PHA 4)

Hạ tầng code cấp: TOÀN BỘ dữ liệu thô gốc đã cấp cho 4 agent domain (Order&Product,
Customer, Payment, Delivery) + output đầy đủ của Policy Agent. Đây là agent DUY NHẤT
nhận lại toàn bộ chuỗi dữ liệu từ đầu, không chỉ output của agent ngay trước nó.

Agent (LLM) tự làm: tự đối chiếu từng evidence_id trong output Policy Agent với dữ
liệu thô gốc — có tồn tại thật không, đúng format không (`order:`, `item:`,
`payment:`, `seller:`, `policy:`). Tự kiểm tra null vs mảng rỗng đúng chuẩn. Tự đếm và
cắt bớt nếu vượt giới hạn số lượng từng field (order_ids ≤5, item_ids ≤5, seller_ids
≤3, payment_ids ≤5, related_order_ids ≤5, product_ids ≤5, category_names ≤5,
root_causes ≤3, responsible_parties ≤3, evidence_ids ≤20, resolution_actions ≤5). Tự
kiểm tra số tiền làm tròn đúng 2 chữ số. Tự kiểm tra thứ tự secondary_issues/
resolution_actions đúng thứ tự cố định. Tự kiểm tra case_status khớp primary_issue. Tự
quyết định PASS (giữ nguyên output Policy Agent, chỉ sửa những gì sai) hoặc FLAG (đánh
dấu case cần xem lại) — Verifier tự sửa lỗi nhỏ (cắt bớt mảng vượt giới hạn, làm tròn
lại số) trực tiếp trong output cuối cùng nó trả về, đây chính là JSON được ghi ra file.

## 3. Bảng luật nghiệp vụ EC_POLICY_V2 (nguồn chân lý — copy nguyên văn vào system prompt Policy Agent, không diễn giải lại)

1. `canceled_order_paid`: `order_status = canceled` VÀ tổng payment > 0.
   → responsible: platform/OLIST_PLATFORM. refund = tổng payment. action:
   issue_full_refund. case_status: action_required. root_cause:
   ORDER_CANCELED_AFTER_PAYMENT.
2. `unavailable_order_paid`: `order_status = unavailable` VÀ tổng payment > 0.
   → responsible: platform/OLIST_PLATFORM. refund = tổng payment. action:
   issue_full_refund. case_status: action_required. root_cause:
   ORDER_UNAVAILABLE_AFTER_PAYMENT.
3. `late_delivery_seller`: giao sau estimated date VÀ carrier nhận hàng sau ÍT NHẤT
   MỘT shipping_limit_date của seller.
   → responsible: seller/<các seller vi phạm>. refund = tổng freight. action:
   refund_freight. case_status: action_required. root_cause:
   SELLER_HANDOFF_AFTER_LIMIT.
4. `late_delivery_logistics`: giao sau estimated date VÀ KHÔNG seller nào bàn giao
   muộn.
   → responsible: logistics_provider/LOGISTICS_PROVIDER. refund = tổng freight.
   action: refund_freight. case_status: action_required. root_cause:
   CARRIER_DELIVERED_AFTER_ESTIMATE.
5. `valid_split_payment`: có từ 2 payment row VÀ reconciled = true.
   → responsible: không có. refund = 0. action: explain_valid_split_payment.
   case_status: no_action. root_cause: MULTIPLE_PAYMENTS_RECONCILED.
6. `unsupported_late_claim`: đơn giao không muộn hơn estimated date VÀ payment khớp.
   → responsible: không có. refund = 0. action: reject_late_refund. case_status:
   no_action. root_cause: DELIVERY_WITHIN_ESTIMATE.

Đã verify bằng dữ liệu thật (50 case chính thức): bảng luật này ĐỦ 100% cho 50 case,
không cần fallback issue thứ 7.

## 4. Secondary issues (thứ tự cố định, chỉ thêm cái nào thỏa)

1. `multi_item_order` 2. `multi_seller_order` 3. `split_payment`
2. `repeat_customer` 5. `multiple_categories`

## 5. Resolution actions (action chính trước, rồi theo thứ tự + rule loại trừ)

1. `review_seller_handoff` (nếu late_delivery_seller) HOẶC `review_carrier_delay`
   (nếu late_delivery_logistics) — chỉ 1 trong 2.
2. `verify_refund_completion`
3. `coordinate_multi_seller_case` (chỉ khi multi_seller_order=True)
4. `verify_payment_allocation` — TUYỆT ĐỐI KHÔNG thêm nếu primary_issue =
   valid_split_payment.

## 6. Cơ chế an toàn vận hành (hạ tầng code, không phải agent)

Đề yêu cầu zip nộp bài PHẢI có đúng 50 file — đây là yêu cầu vận hành, xử lý ở tầng
hạ tầng code, KHÔNG liên quan đến nghiệp vụ nên không vi phạm nguyên tắc "mọi agent
là LLM":

```
for mỗi case trong 50 case:
    try:
        chạy đủ 7 bước pipeline (gọi LLM từng agent theo đúng thứ tự pha)
    except (lỗi API, timeout, JSON không parse được):
        retry tối đa 1-2 lần (chỉ retry đúng agent bị lỗi, không chạy lại từ đầu)
        nếu vẫn lỗi sau retry:
            ghi log rõ ràng vào trace.jsonl (status="AGENT_FAILED", agent nào, lỗi gì)
            VẪN PHẢI ghi ra 1 file output/EC_XXX.json — dùng kết quả gần nhất có được
            từ agent trước đó trong chuỗi (ví dụ nếu Verifier lỗi, dùng nguyên output
            của Policy Agent), kèm cờ cảnh báo trong trace để biết case cần review tay.
```

Đây là cơ chế an toàn vận hành (uptime/reliability), không phải "thay LLM bằng code
để tính nghiệp vụ hộ" — ranh giới quan trọng cần giữ đúng.

## 7. File cần tạo trong repo

- `agents/prompts/order_product_agent.md` (system prompt, xem file 02)
- `agents/prompts/customer_agent.md`
- `agents/prompts/payment_agent.md`
- `agents/prompts/delivery_agent.md`
- `agents/prompts/policy_agent.md`
- `agents/prompts/verifier_agent.md`
- `common/llm_client.py` (hạ tầng gọi OpenRouter, dùng chung cho mọi agent)
- `common/data_loader.py` (hạ tầng đọc CSV, cắt lọc dữ liệu thô theo order_id/
  customer_id — KHÔNG được có logic tính toán nghiệp vụ trong file này)
- `common/schema.py` (định nghĩa JSON schema mong đợi ở output từng agent, dùng để
  validate cấu trúc — không phải validate đúng/sai nghiệp vụ)
- `coordinator.py` (orchestrate thứ tự pha, gọi lần lượt các agent, ghi trace + output)
- `.env.example`
- `tests/` (xem file 03)
- `architecture.md`, `metadata.json` (ở root repo)

## 8. Việc PHẢI làm trước khi báo cáo "hoàn thành"

1. Chạy toàn bộ pipeline (LLM thật) trên 50 case, đối chiếu `primary_issue` với
   `tests/fixtures/expected_primary_issues.json` — log rõ từng case lệch (nếu có),
   không tự động "sửa" theo hướng nào mà không báo cáo.
2. Chạy `tests/` đầy đủ, báo cáo pass/fail rõ ràng.
3. Xác nhận `output/` có đúng 50 file, đúng tên, đúng schema.
4. Đọc lại toàn bộ 7 system prompt 1 lần cuối, xác nhận không có agent nào đang được
   "hỗ trợ" bởi code tính toán nghiệp vụ ẩn phía sau.
