# Hướng dẫn viết Test Case — đảm bảo tuân thủ quy định Ban Tổ Chức

QUAN TRỌNG: vì cả 7 agent đều là LLM (không phải hàm code thuần), test ở đây KHÔNG
phải "unit test hàm Python" theo nghĩa truyền thống (input cố định → output cố định
100%). Test phải kiểm tra: (1) hạ tầng đóng gói đúng dữ liệu thô cho agent, (2) output
của agent LLM đúng SCHEMA (cấu trúc, kiểu dữ liệu, enum hợp lệ), (3) output của agent
LLM đúng NGHIỆP VỤ khi đối chiếu với case thật đã biết trước đáp án. Vì LLM có thể dao
động nhẹ giữa các lần chạy dù đã set temperature thấp, một số test cần chấp nhận
"đúng hầu hết, log rõ case lệch" thay vì đòi hỏi khớp tuyệt đối 100% như code thuần.

## Nhóm 1 — Test hạ tầng đóng gói dữ liệu (code, có thể test cứng 100%)

Đây là phần DUY NHẤT được test như code thuần thông thường, vì đây là hạ tầng, không
phải agent LLM.

### 1.1. `tests/test_data_loader.py`

- Test hạ tầng đọc CSV, lọc đúng dòng theo `order_id` → trả về JSON thô đúng cấu
  trúc (không thiếu cột, không tự tính thêm field nào ngoài dữ liệu gốc).
- Test order không có item → hạ tầng trả về `order_items_rows: []` (mảng rỗng),
  KHÔNG raise lỗi, KHÔNG tự chèn giá trị mặc định nào khác 0/null.
- Test hạ tầng cấp dữ liệu cho Customer Agent: xác nhận
  `all_customer_rows_same_unique_id` và `orders_rows_for_related_customers` được lọc
  đúng theo `customer_unique_id`, KHÔNG tự loại trừ order hiện tại ở bước này (việc
  loại trừ là của Customer Agent, không phải hạ tầng).
- **Assert quan trọng: hạ tầng KHÔNG được có bất kỳ dòng code nào gọi `sum()`,
  so sánh `datetime`, hay if/elif áp luật nghiệp vụ.** Nếu review code thấy có, đây là
  vi phạm kiến trúc, phải sửa ngay — chuyển phần đó vào system prompt của agent tương
  ứng.

### 1.2. `tests/test_llm_client.py`

- Test hàm `call_agent()` gọi đúng model, đúng temperature, đúng
  `response_format: json_object`.
- Test retry khi gặp lỗi 429/timeout — không crash, thử lại đúng số lần quy định.
- Test fallback JSON-extraction bằng regex khi `json.loads()` trực tiếp thất bại.

## Nhóm 2 — Test schema output của từng agent LLM

Chạy agent thật (gọi LLM qua OpenRouter) trên input cụ thể, kiểm tra CẤU TRÚC output
đúng (không kiểm tra giá trị tuyệt đối, vì đây là schema-level test).

### 2.1. `tests/test_order_product_agent_schema.py`

- Gọi Order & Product Agent với input order có item bình thường → assert output có
  đủ key: `order_id`, `order_status`, `items`, `sellers`, `products`, `categories`,
  `multi_item_order`, `multi_seller_order`, `multiple_categories`; đúng kiểu dữ liệu
  (mảng, bool, string).
- Gọi với input order KHÔNG có item (dùng case thật `EC_012`, order_id
  `73628c6d02ed8f6134d9752cd7b83c2a`) → assert `items=[]`, `sellers=[]`,
  `products=[]`, `categories=[]`, cả 3 flag = false. Đây là assert NGHIỆP VỤ chắc
  chắn đúng 100% (không có ambiguity), nên KỲ VỌNG LLM PHẢI TRẢ ĐÚNG mọi lần — nếu
  không, đây là lỗi prompt cần sửa ngay, không phải "chấp nhận dao động".

### 2.2. `tests/test_customer_agent_schema.py`

- Gọi với case thật `EC_047` (order_id `2cfc79d9582e9135c0a9b61fa60e6b21`) → assert
  `repeat_customer=True`, `related_order_ids` chứa đúng
  `81a93b2fa39e104b865b2bc471c16008`, KHÔNG chứa order hiện tại.
- Gọi với case chỉ có 1 order duy nhất → assert `repeat_customer=False`,
  `related_order_ids=[]`.

### 2.3. `tests/test_payment_agent_schema.py`

- Gọi với case có 1 payment khớp expected_total (dùng case thật `EC_001`) → assert
  `reconciled=True`, `difference_brl` ≈ 0.0 (chấp nhận sai số nhỏ do LLM làm tròn,
  nhưng phải `abs(difference_brl) <= 0.10`).
- Gọi với case order không có item (`EC_012`, items=[] từ Order & Product Agent) →
  assert `item_total_brl=0.0`, `freight_total_brl=0.0` (KHÔNG phải null),
  `expected_total_brl=None`, `difference_brl=None`, `reconciled=None`. Đây là assert
  chắc chắn 100%, LLM PHẢI trả đúng — nếu sai, sửa prompt ngay (nhấn mạnh rõ hơn 2
  quy tắc null khác nhau).

### 2.4. `tests/test_delivery_agent_schema.py` — QUAN TRỌNG NHẤT

- Gọi với case thật `EC_002` (order_id `eb09635680fadffb33358e40b05c9029`, 1 seller
  duy nhất, seller trễ hạn) → assert `late_handoff=True` cho seller đó,
  `handoff_variance_hours` nằm trong khoảng ~1.0-1.1 (chấp nhận sai số làm tròn nhỏ).
- Gọi với case order canceled/unavailable (`EC_004`, không có
  `order_delivered_customer_date`) → assert `delivery_variance_hours=None`.
- **Test SYNTHETIC BẮT BUỘC** (không có case thật nào trong 50 case phủ được — đã
  xác nhận qua data reconnaissance 2 vòng độc lập): tự tạo dữ liệu giả — order có 2
  seller, SELLER A có `shipping_limit_date` sớm hơn `order_delivered_carrier_date`
  (seller A trễ), SELLER B có `shipping_limit_date` muộn hơn hoặc bằng
  `order_delivered_carrier_date` (seller B không trễ). Gọi Delivery Agent (LLM) với
  input này, assert:
    - `seller_handoff_analysis` có đúng 2 phần tử.
    - Seller A có `late_handoff=True`, seller B có `late_handoff=False`.
    - `late_handoff_seller_ids` CHỈ chứa seller A.
      Nếu LLM trả sai (ví dụ gộp chung cả 2 seller cùng 1 kết quả, hoặc dùng nhầm mốc
      thời gian chung cho cả 2 seller), đây là bằng chứng cần sửa lại system prompt của
      Delivery Agent — làm rõ hơn ví dụ minh hoạ trong prompt, KHÔNG được "sửa" bằng
      cách thêm code tính hộ.

## Nhóm 3 — Test nghiệp vụ Policy Agent (bắt lỗi thứ tự ưu tiên)

### 3.1. `tests/test_policy_agent_priority_order.py`

- **Test bắt buộc — case EC_002**: build input đúng như hồ sơ điều tra thật của
  EC_002 (có `split_payment=true` vì 2 dòng payment, ĐỒNG THỜI có
  `late_handoff_seller_ids` không rỗng vì seller trễ hạn thật). Gọi Policy Agent
  (LLM), assert `primary_issue == "late_delivery_seller"` (KHÔNG được là
  `valid_split_payment`), và `secondary_issues` CÓ chứa `"split_payment"`. Đây là
  test quan trọng nhất trong toàn bộ bộ test — chạy LẶP LẠI ít nhất 3 lần (vì là
  LLM, cần xác nhận tính ổn định) để chắc chắn agent không thi thoảng trả sai.
- Test action loại trừ: gọi Policy Agent với case có `primary_issue` sẽ ra
  `valid_split_payment`, assert `resolution_actions` KHÔNG chứa
  `"verify_payment_allocation"`.
- Test thứ tự resolution_actions: case `late_delivery_seller` → action đầu tiên
  phải là `"refund_freight"`, action thứ 2 phải là `"review_seller_handoff"` (không
  phải `"review_carrier_delay"`).
- Test đủ cả 6 nhánh primary_issue bằng 6 case thật đại diện (lấy từ bảng đã verify
  2 vòng độc lập, ví dụ mỗi nhánh 2-3 case đại diện), đối chiếu với file
  `tests/fixtures/expected_primary_issues.json` (bảng đầy đủ 50 case →
  primary_issue kỳ vọng).

### 3.2. `tests/test_policy_agent_stability.py`

- Chạy Policy Agent (LLM thật) 5 lần liên tiếp trên CÙNG 1 input (case EC_002), assert
  cả 5 lần đều cho `primary_issue` giống nhau. Nếu dao động, giảm `temperature` xuống
  thấp hơn nữa hoặc thêm ví dụ minh hoạ rõ hơn trong system prompt — KHÔNG được xử lý
  bằng cách thêm lớp code "sửa" kết quả LLM sau khi nhận về.

## Nhóm 4 — Test Verifier Agent (hard-gate checklist, vẫn là LLM)

### 4.1. `tests/test_verifier_agent.py`

- Đưa cho Verifier Agent 1 output Policy Agent CÓ CHỨA evidence_id sai format (thiếu
  order_id) → assert Verifier loại bỏ evidence_id đó khỏi output cuối.
- Đưa evidence_id đúng format nhưng KHÔNG tồn tại thật trong raw data (ví dụ
  `item:<order_id>:99` khi order chỉ có 2 item) → assert Verifier loại bỏ.
- Đưa output Policy Agent có 10 seller_id trong `affected_entities.seller_ids` (vượt
  giới hạn 3) → assert Verifier cắt còn đúng 3.
- Đưa output có `case_status` không khớp `primary_issue` (ví dụ primary_issue=
  valid_split_payment nhưng case_status=action_required) → assert Verifier tự sửa
  lại đúng.
- Đưa output có `confidence=1.5` → assert Verifier clamp về [0,1].

## Nhóm 5 — Integration test / End-to-end

### 5.1. `tests/test_e2e_full_batch.py`

- Chạy TOÀN BỘ pipeline (LLM thật cho cả 7 agent, gọi OpenRouter thật) cho cả 50
  case, assert:
    - Sinh ra đúng 50 file trong `output/`, tên đúng `EC_001.json`..`EC_050.json`.
    - Mỗi file parse được JSON hợp lệ, đủ toàn bộ field bắt buộc theo schema đề bài.
    - Không có evidence_id nào sai format trong toàn bộ 50 file.
- So sánh `primary_issue` của kết quả thật với
  `tests/fixtures/expected_primary_issues.json`:
    - Ghi rõ bao nhiêu/50 case khớp.
    - Với MỖI case KHÔNG khớp, in ra đầy đủ: case_id, primary_issue kỳ vọng,
      primary_issue thực tế, và toàn bộ input đã đưa cho Policy Agent — để người dùng
      tự xem xét là do prompt chưa đủ rõ hay do dữ liệu edge case thật sự khác biệt.
    - KHÔNG được tự động "sửa" kết quả để ép khớp 100% — mục tiêu là phát hiện và báo
      cáo trung thực, việc sửa (nếu cần) là chỉnh lại system prompt, không phải chèn
      logic code đè lên kết quả LLM.

### 5.2. `tests/test_trace_jsonl.py`

- Assert `trace.jsonl` có đủ dòng cho mỗi agent × mỗi case (không tính riêng các lần
  retry).
- Assert mỗi dòng có đủ field: `case_id`, `phase`, `agent`, `timestamp`,
  `input_received_from`, `output_handoff_to`, `model_used`.
- Assert case nào có agent bị lỗi/dùng retry → trace có ghi rõ `status="AGENT_FAILED"`
  hoặc tương đương, không âm thầm bỏ qua.

## Nhóm 6 — Test đóng gói nộp bài

### 6.1. `tests/test_submission_package.py`

- Assert thư mục `output/` chỉ chứa đúng 50 file `.json`, không có file lạ.
- Assert mỗi file JSON có `case_id` bên trong khớp với tên file.
- Assert `architecture.md`, `metadata.json`, `trace.jsonl` tồn tại ở root repo, không
  rỗng, và `metadata.json` khai báo đúng cả 7 agent đều `uses_llm: true`.
- Assert `.env` KHÔNG bị commit (kiểm tra `.gitignore` có dòng `.env`).
- Assert trong code (`agents/prompts/*.md`, `coordinator.py`,
  `common/data_loader.py`) KHÔNG có hàm nào tự tính tổng tiền/so sánh ngày/áp bảng
  luật bằng if-elif nghiệp vụ — review thủ công 1 lượt cuối để xác nhận ranh giới
  "hạ tầng vs agent LLM" được giữ đúng trong toàn bộ codebase.

## Cách chạy toàn bộ test

```bash
# Test hạ tầng (nhanh, không tốn quota LLM)
pytest tests/test_data_loader.py tests/test_llm_client.py -v

# Test schema + nghiệp vụ agent (cần OPENROUTER_API_KEY hợp lệ trong .env, tốn quota)
pytest tests/test_order_product_agent_schema.py tests/test_customer_agent_schema.py \
       tests/test_payment_agent_schema.py tests/test_delivery_agent_schema.py \
       tests/test_policy_agent_priority_order.py tests/test_verifier_agent.py -v

# Test ổn định Policy Agent (chạy lặp nhiều lần, tốn quota nhất)
pytest tests/test_policy_agent_stability.py -v

# Test end-to-end 50 case thật (chạy sau cùng, tốn quota nhiều nhất)
pytest tests/test_e2e_full_batch.py -v
```

Coding agent PHẢI báo cáo rõ ràng: bao nhiêu test pass, bao nhiêu fail, và với test
nghiệp vụ LLM bị lệch — nguyên nhân cụ thể do prompt chưa rõ hay do model chưa đủ tốt
với case đó, KHÔNG được báo "hoàn thành" khi còn test fail hoặc còn case lệch chưa
giải thích được.
