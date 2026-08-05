# CLAUDE.md — K4 Day 09 Multi-Agent E-commerce Dispute Resolution

Đây là repo xây dựng hệ thống multi-agent điều tra khiếu nại thương mại điện tử trên
dữ liệu Olist. Đọc file này trước khi làm bất kỳ việc gì trong repo. Tài liệu chi tiết
đầy đủ nằm trong `.claude/docs/` — đọc đúng file tương ứng với việc đang làm, đừng đoán.

## Tài liệu chi tiết — đọc theo đúng việc đang làm

| Đang làm gì                                                              | Đọc file                                       |
| ------------------------------------------------------------------------ | ---------------------------------------------- |
| Hiểu kiến trúc tổng, ràng buộc cứng, phân vai agent, bảng luật nghiệp vụ | `.claude/docs/00_MASTER_BUILD_INSTRUCTION.md`  |
| Viết/sửa system prompt cho BẤT KỲ agent nào (cả 7 agent)                 | `.claude/docs/02_AGENT_PROMPTS.md`             |
| Viết test cho bất kỳ agent nào                                           | `.claude/docs/03_TEST_CASE_INSTRUCTION.md`     |
| Format `trace.jsonl` / `metadata.json`                                   | `.claude/docs/04_TRACE_AND_METADATA_FORMAT.md` |

**Trước khi động vào agent nào, PHẢI đọc đủ 2 file: `00_MASTER_BUILD_INSTRUCTION.md`
(để biết đúng phần việc, quyền dữ liệu, và thứ tự phụ thuộc của agent đó) và
`02_AGENT_PROMPTS.md` (để lấy đúng system prompt của agent đó, không tự viết lại).**

## Ràng buộc cứng — không thương lượng, không tự ý đổi

1. **CẢ 7 AGENT ĐỀU LÀ LLM CÓ SYSTEM PROMPT RIÊNG** — Coordinator, Order & Product,
   Customer, Payment, Delivery, Policy, Verifier. KHÔNG có agent nào là code thuần.
   KHÔNG được viết hàm Python để tự tính tổng tiền, tự so sánh ngày, tự join dữ liệu,
   tự quyết định luật nghiệp vụ, hay tự validate thay cho agent. Mọi lookup, đối
   chiếu, tính toán, suy luận, quyết định NGHIỆP VỤ đều phải nằm trong lời gọi LLM
   qua system prompt + user prompt của đúng agent đó.
2. **Vai trò của code Python CHỈ LÀ HẠ TẦNG**, không phải nghiệp vụ:
    - Đọc file CSV, cắt/lọc đúng phần dữ liệu liên quan đến `order_id` đang xử lý,
      đóng gói thành JSON để đưa vào user prompt của agent (đây là bước "cấp nguyên
      liệu thô", KHÔNG được tự tính sẵn `expected_total`, `delivery_variance_hours`
      hay bất kỳ số liệu suy luận nào trước khi đưa cho agent).
    - Gọi API OpenRouter, quản lý retry/timeout.
    - Parse JSON agent trả về, truyền sang agent kế tiếp làm input.
    - Ghi `trace.jsonl`, ghi file `output/EC_XXX.json`.
    - Orchestrate đúng thứ tự pha (xem mục 4).
3. Model: đọc từ env, mặc định `inclusionai/ling-3.0-flash:free`, gọi qua OpenRouter
   bằng OpenAI Python SDK, dùng chung cho cả 7 agent (chỉ đổi system prompt/user prompt
   theo từng agent). Tên model PHẢI khai báo cứng trong code (không chỉ trong `.env`)
   — yêu cầu chấm điểm của đề. Mỗi agent ≤10B tham số.
4. Thứ tự pha BẮT BUỘC, không được đổi (mọi agent đều gọi LLM ở mỗi pha):
   `Order & Product Agent` (chạy trước, mọi agent domain khác phụ thuộc output của nó)
   → fan-out `Customer / Payment / Delivery Agent` (song song)
   → fan-in `Policy Agent` (chờ đủ cả 3 nhánh trên)
   → `Verifier Agent` (chạy sau cùng — VẪN LÀ LLM, có system prompt riêng để tự đối
   chiếu ngược lại dữ liệu thô ban đầu và output của Policy Agent, không phải hàm
   validate bằng code).
5. Mỗi agent nhận dữ liệu thô (JSON) đúng phạm vi domain của mình, TỰ dùng LLM để
   lookup/tính toán/so sánh/suy luận trong system prompt, rồi trả output structured
   JSON cho agent kế tiếp.
6. Output PHẢI đủ 50 file `output/EC_001.json`..`EC_050.json`, kể cả khi 1 agent nào
   đó lỗi/timeout ở 1 case — bắt buộc có retry (tối đa 1-2 lần) ở tầng hạ tầng code,
   không bao giờ được để thiếu file.
7. Mọi số tiền và variance giờ làm tròn 2 chữ số thập phân — đây là yêu cầu output,
   agent (LLM) phải tự làm tròn đúng trong lúc suy luận, không có bước code làm tròn
   hộ sau đó.
8. Evidence ID phải do agent tự build từ dữ liệu thô được cấp — không tự bịa
   order_id/seller_id/product_id nào không có trong dữ liệu đưa vào. Verifier Agent
   (LLM) có nhiệm vụ tự đối chiếu lại evidence_id với dữ liệu thô gốc trong prompt của
   chính nó để phát hiện hallucination — đây là lý do Verifier phải nhận LẠI dữ liệu
   thô gốc (không chỉ nhận output của Policy Agent) làm input.
9. `.env` KHÔNG được commit. Dùng `.env.example` ở root repo làm template.

## Bẫy đã biết — do đã verify bằng dữ liệu thật (50 case chính thức), viết prompt để tránh agent code sai lại

- Case có `split_payment=True` (secondary issue) KHÔNG có nghĩa `primary_issue` là
  `valid_split_payment`. Ví dụ thật: `EC_002` có 2 dòng payment nhưng
  `primary_issue = late_delivery_seller` vì seller trễ hạn (điều kiện này đứng trước
  trong thứ tự ưu tiên). System prompt của Policy Agent PHẢI nhấn mạnh rõ điều này
  bằng ví dụ cụ thể, không chỉ liệt kê bảng luật suông.
- `handoff_variance_hours` tính RIÊNG theo `shipping_limit_date` của TỪNG seller,
  không dùng mốc sớm nhất chung toàn order cho mọi seller — Delivery Agent phải được
  nhắc rõ điều này trong prompt.
- Bộ 50 case thật KHÔNG có case nào vừa multi-seller vừa có seller thật sự trễ hạn —
  bắt buộc viết synthetic test riêng cho tình huống này (xem `03_TEST_CASE_INSTRUCTION.md`).
- `item_total_brl` / `freight_total_brl` (trong `financial_resolution`) khi order
  không có item = `0.0`, KHÁC với `expected_total_brl` / `difference_brl` /
  `reconciled` (trong `payment_reconciliation`) khi order không có item = `null`.
  Payment Agent phải được nhắc rõ 2 quy tắc null khác nhau này trong prompt.
- `related_order_ids` chỉ xuất hiện trong `customer_context`, TUYỆT ĐỐI không được
  lẫn vào `affected_entities.order_ids`.
- Thứ tự `secondary_issues` và `resolution_actions` là thứ tự CỐ ĐỊNH theo đề, không
  phải thứ tự "phát hiện được" — system prompt của Policy Agent phải liệt kê rõ thứ
  tự này.

## Trước khi báo cáo "hoàn thành" bất kỳ phần nào

1. Chạy toàn bộ pipeline (LLM thật cho cả 7 agent) trên 50 case, đối chiếu
   `primary_issue` với `tests/fixtures/expected_primary_issues.json` (bảng đã verify
   2 vòng độc lập từ dữ liệu thật) — log rõ từng case lệch kèm lý do, không im lặng
   bỏ qua sai lệch.
2. Chạy đủ bộ test trong `.claude/docs/03_TEST_CASE_INSTRUCTION.md`, báo rõ số test
   pass/fail — không báo "xong" khi còn test fail.
3. Xác nhận `output/` có đúng 50 file, đúng tên, đúng schema.
4. Không tự ý đổi agent nào đó từ LLM sang code thuần vì lý do "đơn giản hoá", "an
   toàn hơn", hay "tránh hallucination" — nếu thấy rủi ro độ chính xác ở agent nào,
   báo lại cho người dùng quyết định (sửa prompt, thêm ví dụ, đổi model...), không tự
   ý thay đổi kiến trúc đã chốt. Nếu có điểm không rõ trong tài liệu, dừng lại hỏi
   thay vì tự suy đoán.
