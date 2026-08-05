# Member Role Report — Day 9: Multi Agent A2A

## 1. Thông tin cá nhân

| Thông tin       | Nội dung                                                                |
| --------------- | ------------------------------------------------------------------------ |
| Họ và tên       | Phạm Minh Hiếu                                                          |
| MSSV            | 2A202601562                                                              |
| Khóa/Lớp        | K4                                                                      |
| Vai trò chính   | Data & LLM Infrastructure — Phased Fan-out/Fan-in Multi-Agent Pipeline  |
| Ngày hoàn thành | 2026-08-05                                                              |

## 2. Vai trò và phạm vi công việc

### Phần việc sở hữu

| Module/deliverable | File/hàm phụ trách | Input nhận vào | Output bàn giao | Trạng thái |
| ------------------ | ------------------- | --------------- | ------------------- | ------------------------------------- |
| Data Store hạ tầng (đọc/lọc CSV thô) | `common/data_loader.py` (`DataStore`) | 7 CSV Olist trong `data/`, `order_id`/`customer_unique_id` | Payload dict theo từng pha (`get_order_product_payload`, `get_customer_payload`, `get_payment_payload`, ...) cho từng agent | Hoàn thành |
| LLM Client hạ tầng | `common/llm_client.py` (`call_agent`) | System prompt + payload JSON | `(parsed_json, meta)` — retry lỗi API/429/JSON, throttle giữa các lần gọi | Hoàn thành |
| Schema validator cấu trúc | `common/schema.py` | Output thô từ 6 agent LLM | Danh sách lỗi thiếu key/sai kiểu, dùng để trigger retry hạ tầng | Hoàn thành |
| Coordinator orchestrator 4 pha | `coordinator.py` (`run_agent`, `reshape_policy_output_to_final`, `build_empty_final`) | `input/EC_*.json`, prompts, `DataStore` | `output/EC_*.json`, `trace.jsonl` | Một phần (chạy đủ 50 case ra `output.zip`, nhưng thư mục `output/` và `trace.jsonl` hiện commit trong nhánh chỉ giữ lại kết quả một phần do rate limit khi chạy lại) |
| System prompts cho 6 agent LLM | `agents/prompts/*.md` | Quy tắc `EC_POLICY_V2`, taxonomy, công thức ráp JSON cuối | Prompt chuyên biệt cho Order&Product, Customer, Payment, Delivery, Policy, Verifier | Hoàn thành |

Kiến trúc này là một phương án triển khai độc lập tôi tự xây trên nhánh `hieu`, khác với kiến trúc 8-lượt tuần tự (`src/ecommerce_a2a/pipeline.py`) mà nhóm đã thống nhất chốt trên `main`. Tôi lấy đây làm phần việc cá nhân để đối chiếu, thử nghiệm phương án kiến trúc thay thế (4 pha, có fan-out song song) trước khi nhóm chốt bản chung.

### Việc hỗ trợ ngoài phạm vi chính

| Hoạt động | Thành viên/module được hỗ trợ | Kết quả |
| --------- | ------------------------------ | -------- |
| Viết bộ test hạ tầng không gọi LLM | `tests/test_data_loader.py`, `tests/test_llm_client.py` | Đảm bảo `data_loader.py` không lẫn logic nghiệp vụ (không `sum()`, không so sánh datetime) bằng cách kiểm tra AST |
| Đối soát dữ liệu thô Olist trước khi thiết kế payload | `data_recon_report.md`, `data_recon_raw.json` | Khảo sát 50 case input + 9 CSV: xác nhận đủ 50/50 case join được `claimed_order_id`, phân phối `order_status` (delivered 36, canceled 8, unavailable 6) |

## 3. Kết quả theo vai trò

| Nhiệm vụ đã thực hiện | File/hàm/artifact liên quan | Kết quả bàn giao | Cách xác minh |
| ---------------------- | ---------------------------- | ------------------ | -------------- |
| Xây hạ tầng đọc/lọc CSV thuần (không rẽ nhánh nghiệp vụ) | `common/data_loader.py` | Payload dict cho từng pha, đã xác minh không có `sum()`/so sánh `datetime` trong file này | `pytest tests/test_data_loader.py` (13 test hạ tầng của `data_loader.py` + `llm_client.py` chạy pass trong lần kiểm tra cục bộ) |
| Xây hạ tầng gọi LLM có retry/throttle | `common/llm_client.py` | `call_agent()` retry theo `Retry-After` của provider, tự tắt `response_format` khi model không hỗ trợ structured output | `pytest tests/test_llm_client.py` (dùng `unittest.mock`, không tốn quota) |
| Orchestrator 4 pha (fan-out Customer/Payment/Delivery song song, fan-in Policy) | `coordinator.py` | 50 file `output/EC_*.json` đóng gói trong `output.zip` từ một lần chạy đầy đủ | Đã mở `output.zip`, đối chiếu `output/EC_004.json` khớp schema `CaseOutput` (primary_issue, payment_reconciliation, root_cause_analysis đầy đủ) |

Nêu một output cụ thể mà phần việc của bạn tạo ra hoặc giúp xác minh:

`output/EC_004.json` (trong `output.zip`) là ví dụ cụ thể pipeline 4 pha do tôi xây tạo ra: case này có `order_status = canceled` và đã thanh toán (`payment_total_brl = 290.16`), hệ thống tự suy luận đúng `primary_issue = "canceled_order_paid"`, gán trách nhiệm cho `platform`/`OLIST_PLATFORM`, đối chiếu tiền khớp (`difference_brl = 0.0`), và giữ `secondary_issues = ["multi_item_order"]` vì order có 2 item — đúng công thức `EC_POLICY_V2` mà `agents/prompts/policy_agent.md` mô tả.

## 4. Giải thích phần kỹ thuật đã thực hiện

### Vấn đề cần giải quyết

Phần tôi phụ trách là lớp hạ tầng (infrastructure) đứng giữa 9 CSV Olist thô và 6 agent LLM: đọc/lọc dữ liệu đúng theo `order_id`/`customer_unique_id`, gọi LLM có retry an toàn khi bị rate-limit hoặc trả sai định dạng, và điều phối đúng thứ tự 4 pha (tuần tự cho pha phụ thuộc dữ liệu, song song cho các pha độc lập) mà không để bất kỳ dòng code hạ tầng nào tự quyết định nghiệp vụ (root cause, responsible party, refund).

### Cách triển khai

1. **`DataStore` (`common/data_loader.py`)**: mỗi hàm `get_*_payload()` chỉ lọc `DataFrame` theo khóa liên quan (`order_id`, `seller_id`, `product_id`, `customer_unique_id`) rồi convert sang `list[dict]` bằng `_rows()` (thay `NaN` bằng `None`). Không gọi `sum()`, không so sánh `datetime`, không `if/elif` áp luật — được assert bằng AST trong `test_data_loader_has_no_business_logic`.
2. **`call_agent` (`common/llm_client.py`)**: gọi OpenAI-compatible endpoint (OpenRouter/local proxy), `response_format=json_object`, có `_parse_json` fallback trích JSON bằng regex khi model trả kèm code fence, retry theo `_retry_after_seconds()` parse từ message lỗi 429 dạng `"reset after 1m 4s"`, và một throttle tối thiểu giữa các lần gọi (kể cả giữa các thread song song ở pha fan-out) để tránh dồn request.
3. **`coordinator.py` — 4 pha cố định**:
   - Pha 1: Order & Product Agent (tuần tự, các pha sau phụ thuộc kết quả này).
   - Pha 2: fan-out Customer / Payment / Delivery Agent chạy song song bằng `ThreadPoolExecutor`.
   - Pha 3: Policy Agent (fan-in, nhận toàn bộ 4 finding trước đó).
   - Pha 4: Verifier Agent.
   - Mỗi lượt gọi qua `run_agent()`: ngoài retry lỗi API (đã xử lý trong `call_agent`), còn retry khi JSON đúng cú pháp nhưng thiếu key bắt buộc (`common/schema.py` validate cấu trúc, không validate đúng/sai nghiệp vụ).
   - Nếu Verifier Agent lỗi hẳn sau retry, `reshape_policy_output_to_final()` ráp JSON cuối thuần túy từ các finding đã có (không tự suy luận thêm) để vẫn ra đủ file đúng schema thay vì bỏ trống.

### Input, output và contract

| Thành phần | Mô tả |
| ---------- | ------ |
| Input | `input/EC_*.json` (`claimed_order_id`, `policy_version`) và 7 CSV Olist trong `data/` |
| Output | `output/EC_*.json` theo schema `CaseOutput`, `trace.jsonl` ghi 1 dòng/agent/case |
| Module phụ thuộc | `pandas`, `openai` (SDK trỏ `base_url` OpenRouter/local proxy), `python-dotenv` |
| Module sử dụng output | `agents/prompts/verifier_agent.md` (mô tả công thức ráp JSON cuối), `tests/test_submission_package.py` (kiểm tra `output/` trước khi nộp) |
| Điều kiện lỗi cần xử lý | HTTP 429 rate-limit (đọc `Retry-After` từ message lỗi), model không hỗ trợ `response_format` (tự tắt structured output), JSON bọc trong code fence Markdown, output đúng JSON nhưng thiếu field bắt buộc |

### Cách xác minh

```bash
pytest tests/test_data_loader.py tests/test_llm_client.py -q
```

- **Kết quả mong đợi:** Toàn bộ test hạ tầng (không gọi LLM thật) pass, xác nhận `DataStore` không lẫn logic nghiệp vụ và `call_agent` retry/throttle đúng như thiết kế.
- **Kết quả thực tế:** 13/13 test pass (đã chạy kiểm tra cục bộ trên nhánh `hieu`).
- **Artifact/log:** `output.zip` (50/50 file `EC_001.json`–`EC_050.json` từ một lần chạy đầy đủ pipeline). Lưu ý: `output/` và `trace.jsonl` hiện commit trong nhánh `hieu` chỉ còn một phần kết quả (6 file `EC_001`–`EC_006`, 35 dòng trace) do lần chạy lại sau đó bị giới hạn rate limit của model free-tier — tôi không ghi đè phần này là "đã chạy đủ 50 case" vì chưa xác minh lại được trạng thái mới nhất.

## 5. Một quyết định kỹ thuật quan trọng

- **Bối cảnh:** Cần chọn cách điều phối 6 lượt gọi agent LLM sao cho vừa nhanh (đỡ tốn thời gian gọi API tuần tự) vừa giữ đúng ràng buộc phụ thuộc dữ liệu (Payment/Delivery cần `items`/`sellers` do Order & Product Agent xác định trước).
- **Các phương án đã cân nhắc:**
  1. *Tuần tự hoàn toàn 6 lượt*: gọi lần lượt từng agent, đơn giản nhưng tốn thời gian gấp nhiều lần vì Customer/Payment/Delivery không phụ thuộc lẫn nhau.
  2. *4 pha, fan-out song song ở pha 2*: Order & Product chạy trước (pha 1) để cung cấp `items`/`sellers`/`order_status`; Customer, Payment, Delivery chạy song song bằng `ThreadPoolExecutor` (pha 2) vì độc lập với nhau; Policy fan-in nhận cả 4 finding (pha 3); Verifier chốt (pha 4).
- **Phương án đã chọn:** Phương án 2 (4 pha, fan-out/fan-in).
- **Lý do:** Giảm số lượt gọi tuần tự từ 6 xuống còn 4 "bước thời gian", trong khi vẫn tôn trọng đúng phụ thuộc dữ liệu thực tế (Payment cần `items` để đối soát tổng tiền, Delivery cần `sellers`/timestamp từ Order & Product). Việc tách 3 agent độc lập ra chạy song song không làm thay đổi nội dung dữ liệu mỗi agent nhận được so với chạy tuần tự.
- **Bằng chứng quyết định phù hợp:** `common/data_loader.py` không có hàm nào của Customer/Payment/Delivery đọc kết quả của nhau (mỗi hàm chỉ nhận `order_id` hoặc `items` đã có sẵn từ pha 1), nên chạy song song không đổi kết quả; `tests/test_data_loader.py::test_payment_payload_passthrough_items` xác nhận payload Payment chỉ truyền `items` mà không tự tính toán gì thêm.

## 6. Một lỗi hoặc blocker đã xử lý

- **Triệu chứng/lỗi nguyên văn:** Provider LLM trả lỗi rate-limit dạng `"reset after 1m 4s"` (429), gây gián đoạn khi gọi nhiều agent liên tiếp hoặc song song trong pha fan-out.
- **Lệnh hoặc bước tái hiện:** Chạy `coordinator.py` cho nhiều case liên tiếp trên model free-tier trong lúc pha 2 gọi song song 3 agent cùng lúc bằng `ThreadPoolExecutor`.
- **Nguyên nhân gốc:** Backoff cố định (exponential mù) không khớp với thời gian reset thật của provider, dẫn đến retry quá sớm và tiếp tục bị 429; đồng thời việc gọi 3 agent song song không giãn cách khiến request dồn cục ngay tại thời điểm bắt đầu mỗi pha.
- **Cách xử lý:** Thêm `_retry_after_seconds()` trong `common/llm_client.py` để parse trực tiếp thời gian reset từ message lỗi (`"reset after Xm Ys"`) và `time.sleep(retry_after + 1)` thay vì đoán mù; thêm cơ chế throttle tối thiểu giữa hai lần gọi API bất kỳ (`LLM_MIN_INTERVAL_SECONDS`, dùng chung `threading.Lock` để áp dụng cả cho các thread song song ở pha fan-out).
- **Cách xác minh sau khi sửa:** `pytest tests/test_llm_client.py::test_call_agent_retries_then_succeeds` (mock 429 rồi thành công ở lần retry) pass; xác nhận một lần chạy đầy đủ 50 case tạo ra `output.zip` với đủ 50/50 file.
- **Điều học được:** Với rate-limit provider, đọc đúng thời gian reset do provider báo (nếu có) an toàn hơn backoff cố định — tránh vừa retry quá sớm (vẫn bị chặn) vừa retry quá trễ (lãng phí thời gian không cần thiết).

Chưa xử lý xong:

- **Phạm vi bị ảnh hưởng:** Thư mục `output/` và `trace.jsonl` hiện commit trong nhánh `hieu` chỉ còn 6/50 file và 35 dòng trace (không phải kết quả của lần chạy đầy đủ đã tạo ra `output.zip`).
- **Những gì đã loại trừ:** Không phải lỗi schema (6 file đang có đều hợp lệ theo `common/schema.py`); nguyên nhân nhiều khả năng là một lần chạy lại sau đó bị dừng giữa chừng vì rate-limit của model free-tier, chưa kịp ghi đè lại đủ 50 file trước khi commit.
- **Bước tiếp theo:** Chạy lại `coordinator.py --all` với `LLM_MIN_INTERVAL_SECONDS` đủ lớn cho model đang dùng, sau đó đối chiếu `output/` mới với `output.zip` bằng `tests/test_submission_package.py` trước khi coi là hoàn thành.

## 7. Hiểu biết về luồng end-to-end

**Câu trả lời:**

1. **Dữ liệu đi từ CSV Olist đến từng agent như thế nào?**
   `input/EC_xxx.json` chứa `claimed_order_id`. `DataStore` đọc 1 lần 7 CSV Olist khi khởi tạo, sau đó mỗi `get_*_payload()` lọc đúng dòng liên quan theo `order_id`/`seller_id`/`product_id`/`customer_unique_id` và trả về `list[dict]` (NaN đã chuẩn hóa thành `None`). Payload này được `coordinator.py` truyền thẳng làm `user` message JSON cho từng agent LLM — không có bước tính toán/suy luận nào ở tầng Python.

2. **Ground-truth và cách đo chất lượng dùng trong bài lab ra sao?**
   Ground-truth là `EC_POLICY_V2`: bảng quy tắc ánh xạ điều kiện dữ liệu (order_status, timestamp giao hàng, số payment row, tổng tiền) sang `primary_issue`/`responsible_party`/`refund`/`action`. Chất lượng đo bằng mức khớp giữa `case_assessment.primary_issue` do Policy Agent suy luận với kỳ vọng theo policy (như cách `tests/test_policy_agent_priority_order.py` đối chiếu với `tests/fixtures/expected_primary_issues.json`).

3. **Quality checks khác gì so với việc theo dõi rate-limit/lỗi hạ tầng?**
   Quality checks (ở tầng tôi phụ trách) là kiểm tra cấu trúc: đủ key bắt buộc, đúng kiểu dữ liệu, evidence_id đúng pattern (`common/schema.py`, `EVIDENCE_ID_PATTERN` trong `coordinator.py`) — không liên quan đến việc agent LLM có đúng nghiệp vụ hay không. Theo dõi lỗi hạ tầng (429, JSON không parse được) là một lớp riêng, xử lý ở `common/llm_client.py`, xảy ra trước khi output kịp tới bước quality check.

4. **Vì sao phải giữ nguyên cùng 50 case input khi thử các phiên bản pipeline?**
   Giữ cố định input giúp so sánh công bằng giữa kiến trúc tuần tự 6 lượt và kiến trúc 4 pha fan-out/fan-in mà tôi thử: cùng dữ liệu đầu vào, chỉ khác cách điều phối, nên chênh lệch primary_issue/refund giữa các lần chạy phản ánh đúng khác biệt do model suy luận (hoặc lỗi hạ tầng), không phải do input thay đổi.

5. **Một lần chạy pipeline được coi là thành công dựa trên artifact/metric nào?**
   - Artifact: đủ 50 file `output/EC_001.json`–`EC_050.json` (đã có trong `output.zip` từ một lần chạy đầy đủ), `trace.jsonl` có đủ dòng cho từng agent/case, không có dòng `status: FAILED`.
   - Metric: `common/schema.py` không báo lỗi cấu trúc, evidence_id khớp `EVIDENCE_ID_PATTERN`, `payment_reconciliation.difference_brl` khớp trong sai số cho phép (như case `EC_004` đã kiểm tra: `difference_brl = 0.0`).

## 8. Cam kết của thành viên

Đánh dấu sau khi tự kiểm tra:

- [x] Nội dung báo cáo phản ánh đúng phần việc và mức hiểu của tôi.
- [x] Tôi có thể giải thích luồng end-to-end, không chỉ module mình phụ trách.
- [x] Tôi không ghi "đã chạy thành công" cho phần chưa được kiểm chứng.
- [x] Báo cáo không chứa `.env`, API key, token hoặc secret.
- [x] Báo cáo này không phải bản sao nguyên văn của báo cáo nhóm hoặc báo cáo thành viên khác.

**Họ và tên:** Phạm Minh Hiếu
**Ngày xác nhận:** 2026-08-05
