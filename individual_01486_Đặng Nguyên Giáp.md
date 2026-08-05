# Member Role Report - Day 9: Multi Agent A2A

## 1. Thông tin cá nhân

| Thông tin | Nội dung |
| --- | --- |
| Họ và tên | Đặng Nguyên Giáp |
| MSSV | 2A202601486 |
| Khóa/Lớp | K4 |
| Vai trò chính | Full pipeline owner (solo, nhánh `giáp`) - tự xây dựng toàn bộ 6 agent, rule engine deterministic, LLM client dùng chung và Verifier trước khi ghi output |
| Ngày hoàn thành | 2026-08-05 |

## 2. Vai trò và phạm vi công việc

### Phần việc sở hữu

| Module/deliverable | File/hàm phụ trách | Input nhận vào | Output bàn giao | Trạng thái |
| --- | --- | --- | --- | --- |
| Data layer | `src/data_layer.py`: `DataStore.load`, `get_order`, `get_items`, `get_payments`, `get_related_order_ids` | 9 file CSV Olist trong `data/` | Object `DataStore` load một lần, dùng chung cho toàn bộ agent | Hoàn thành |
| Coordinator (orchestrator) | `src/coordinator.py`: `run_case` | Một case từ `input/EC_xxx.json` | Gọi tuần tự 4 agent domain, gộp evidence, gọi Policy Agent rồi Verifier Agent, build object output theo đúng schema | Hoàn thành |
| Customer Agent | `src/agents/customer_agent.py` | `case`, `DataStore` | `customer_unique_id`, `related_order_ids` (cap 5), 1 câu tóm tắt LLM | Hoàn thành |
| Order & Product Agent | `src/agents/order_product_agent.py` | `case`, `DataStore` | `items`, `seller_ids`, `product_ids`, `category_names` giữ thứ tự xuất hiện gốc trong CSV | Hoàn thành |
| Payment Agent | `src/agents/payment_agent.py` + `src/calculations.py`: `compute_payment_reconciliation` | `items`, payment rows | `payment_reconciliation` (item_total, freight_total, expected_total, payment_total, difference, reconciled) | Hoàn thành |
| Delivery Agent | `src/agents/delivery_agent.py` + `src/calculations.py`: `compute_delivery_analysis` | `order`, `items` | `delivery_variance_hours`, `seller_handoff_analysis`, `late_handoff_seller_ids`, `is_late_delivery` | Hoàn thành |
| Policy Agent | `src/agents/policy_agent.py` + `src/policy.py`: `determine_primary_issue`, `determine_secondary_issues`, `build_actions`, `compute_confidence` | Evidence gộp từ 4 agent domain | `primary_issue`, `secondary_issues`, `case_status`, `confidence`, `responsible_parties`, `refund_brl`, `root_cause`, `actions` | Hoàn thành |
| Verifier Agent | `src/agents/verifier_agent.py` + `src/verifier.py`: `validate` | Output nháp trước khi ghi file | `is_valid`, danh sách `issues` (limit mảng, evidence ID có thật, `confidence` trong `[0,1]`, `case_status` hợp lệ) | Hoàn thành |
| Evidence builder | `src/evidence.py`: `build_evidence_ids` | `order_id`, `items`, `payments`, seller chịu trách nhiệm, `root_cause` | `evidence_ids` chỉ gồm ID dựng được trực tiếp từ dữ liệu đã truy xuất, cap 20 | Hoàn thành |
| LLM client dùng chung | `src/llm_client.py`: `get_client`, `call_llm` | System/user prompt của từng agent | Gọi Groq API thật (`llama-3.1-8b-instant`), retry có backoff khi rate-limit, ghi log vào trace | Hoàn thành |
| Trace logger | `src/trace.py`: `TraceLogger.log` | Field tùy agent (case_id, agent, prompt, response, error...) | `logging/trace.jsonl`, truncate đầu mỗi lần chạy, ghi 1 dòng JSON/lần gọi, thread-safe bằng lock | Hoàn thành |
| Entry point chạy song song | `main.py`: `process_case`, `main` | Toàn bộ `input/EC_*.json` | Chạy 50 case qua `ThreadPoolExecutor` (2 worker), ghi `output/EC_xxx.json`, in tóm tắt OK/FAILED | Hoàn thành |
| Script đối chiếu độc lập | `scripts_verify_independent.py` | `output/EC_*.json` và CSV gốc | Tính lại `delivery_variance_hours`, payment reconciliation bằng pandas thuần, không dùng lại code trong `src/`, để phát hiện lệch số | Hoàn thành |
| Kiểm tra kết nối LLM | `test_groq_connection.py` | `GROQ_API_KEY` trong `.env` | Xác nhận gọi được model 8B thật trước khi chạy full batch | Hoàn thành |

Vì đây là bản làm solo (nhánh `giáp`), tôi nhận ownership toàn bộ pipeline: từ đọc CSV, tính toán deterministic, áp policy, gọi LLM thật cho từng agent, đến verify và ghi file. Ranh giới rõ nhất tôi tự đặt ra là tách chức năng suy luận số học/thứ tự ưu tiên (deterministic, trong `calculations.py` và `policy.py`) khỏi phần diễn giải ngôn ngữ tự nhiên (LLM, trong từng `agents/*.py`), để kết quả cấu trúc luôn tái lập được qua nhiều lần chạy.

### Việc hỗ trợ ngoài phạm vi chính

| Hoạt động | Thành viên/module được hỗ trợ | Kết quả |
| --- | --- | --- |
| Viết `architecture.md` mô tả sơ đồ luồng và ranh giới deterministic/LLM | Toàn bộ pipeline solo | Tài liệu tham chiếu khi giải thích vì sao mỗi agent có đúng 1 lời gọi LLM thật, không mock |
| Viết script đối chiếu độc lập không tái sử dụng code chính | Tự kiểm chứng số liệu | `scripts_verify_independent.py` tính lại bằng pandas thuần để chéo kiểm `delivery_variance_hours` và payment reconciliation trong `output/EC_*.json` |

## 3. Kết quả theo vai trò

| Nhiệm vụ đã thực hiện | File/hàm/artifact liên quan | Kết quả bàn giao | Cách xác minh |
| --- | --- | --- | --- |
| Chạy toàn bộ 50 case qua 6 agent | `main.py` | `output/EC_001.json` đến `output/EC_050.json` | `python main.py` |
| Đảm bảo mỗi agent có lời gọi LLM thật, không mock | `src/llm_client.py`, `logging/trace.jsonl` | Mỗi case có 6 lần gọi Groq (1 agent = 1 lần), log đầy đủ prompt/response | Đếm dòng `agent` trong `logging/trace.jsonl` theo từng `case_id` |
| Kiểm tra model dùng đúng ràng buộc ≤10B | `test_groq_connection.py`, `logging/metadata.json` | Xác nhận model `llama-3.1-8b-instant` (8B tham số) | `python test_groq_connection.py` |
| Đối chiếu số liệu độc lập, không tái sử dụng code chính | `scripts_verify_independent.py` | So khớp `delivery_variance_hours` và payment reconciliation giữa output và tính lại từ CSV | `python scripts_verify_independent.py` |
| Xác thực output trước khi ghi file | `src/verifier.py`, `src/agents/verifier_agent.py` | `is_valid=True` với 0 issue cho các case hợp lệ | Đọc field `verification_note`, `issues` trong `logging/trace.jsonl` |

Artifact cụ thể: `logging/trace.jsonl` của lần chạy solo này ghi lại đúng 6 lời gọi LLM thật (Groq, model 8B) cho mỗi case trong 50 case, cộng với các dòng log lỗi/retry nếu có rate limit — đây là bằng chứng trực tiếp rằng pipeline không mock LLM, khác với cách một số phần việc nhóm dùng model local qua `transformers`.

## 4. Giải thích phần kỹ thuật đã thực hiện

### Vấn đề cần giải quyết

Bài lab yêu cầu một pipeline 6-agent giải quyết khiếu nại e-commerce, trong đó: (1) số liệu tài chính và thời gian giao hàng phải đúng và tái lập được qua nhiều lần chạy, (2) mỗi agent phải có handoff và một lời gọi LLM thật (không mock) để tạo phần diễn giải, (3) ràng buộc model ≤10B tham số cho mỗi lời gọi, và (4) output cuối phải qua một lớp verify trước khi ghi file, evidence phải dựng được trực tiếp từ dữ liệu đã truy xuất.

### Cách triển khai

Tôi tách kiến trúc thành 2 lớp rõ ràng:

1. **Lớp deterministic** (`data_layer.py`, `calculations.py`, `policy.py`, `evidence.py`, `verifier.py`): không phụ thuộc LLM, chạy giống nhau cho toàn bộ 50 case. `calculations.py` tính `delivery_variance_hours` bằng chênh lệch giờ giữa `order_delivered_customer_date` và `order_estimated_delivery_date`, và tính `handoff_variance_hours` theo từng seller dựa trên `shipping_limit_date` nhỏ nhất của seller đó so với `order_delivered_carrier_date`. `policy.py` áp `EC_POLICY_V2` theo đúng thứ tự ưu tiên cứng: canceled/unavailable đã thanh toán → late delivery do seller → late delivery do logistics → split payment hợp lệ → khiếu nại trễ không có cơ sở (fallback conservative).
2. **Lớp LLM** (`llm_client.py` + từng file trong `agents/`): mỗi agent domain (Customer, Order & Product, Payment, Delivery, Policy, Verifier) gọi `call_llm` đúng một lần với system prompt riêng, dùng chung một Groq client (`llama-3.1-8b-instant`, temperature 0.0, có retry backoff khi gặp rate limit `429`). LLM chỉ tạo câu tóm tắt/giải thích ngắn dựa trên số liệu đã tính sẵn, không được giao nhiệm vụ tính toán hay quyết định thứ tự ưu tiên.

`coordinator.py` là nơi duy nhất tổng hợp evidence liên domain: gọi Customer, Order & Product, Payment, Delivery Agent độc lập, sau đó truyền toàn bộ evidence vào Policy Agent, rồi build object output đúng theo 9 field bắt buộc, cuối cùng gọi Verifier Agent trước khi trả về cho `main.py` ghi file.

### Input, output và contract

| Thành phần | Mô tả |
| --- | --- |
| Input | Một case JSON trong `input/EC_xxx.json` gồm `case_id`, `customer_request.claimed_order_id`, `investigation_scope` |
| Output | Dict theo schema output (case_assessment, affected_entities, customer_context, product_context, delivery_analysis, payment_reconciliation, root_cause_analysis, evidence_ids, financial_resolution, resolution_actions), ghi ra `output/<case_id>.json` |
| Module phụ thuộc | `pandas` (đọc CSV), `groq` SDK, `python-dotenv` (đọc `GROQ_API_KEY` từ `.env`) |
| Module sử dụng output | `main.py` ghi file, `scripts_verify_independent.py` đối chiếu lại |
| Điều kiện lỗi cần xử lý | `claimed_order_id` không có trong CSV orders (raise `ValueError`), payment/timestamp rỗng hoặc NaN (trả `None` thay vì crash), Groq API rate limit 429 (retry với backoff tăng dần theo `attempt`), evidence ID không tồn tại trong dữ liệu đã truy xuất (Verifier chặn) |

### Cách xác minh

```bash
python test_groq_connection.py
python main.py
python scripts_verify_independent.py
```

- **Kết quả mong đợi:** kết nối Groq thành công với model 8B; toàn bộ 50 case in ra `[EC_xxx] OK`; script đối chiếu độc lập không báo mismatch.
- **Kết quả thực tế:** commit `giáp` chứa đủ `output/EC_001.json` đến `output/EC_050.json` và `logging/trace.jsonl`, `logging/metadata.json` mô tả rõ provider/model dùng chung cho 6 agent.
- **Artifact/log:** `logging/trace.jsonl`, `logging/metadata.json`, `output/EC_*.json`. `.env` chứa `GROQ_API_KEY` không được commit (đã có `.gitignore`, `.env.example` chỉ có key rỗng làm mẫu).

## 5. Một quyết định kỹ thuật quan trọng

- **Bối cảnh:** Ràng buộc bài lab là mỗi agent dùng model ≤10B tham số. Có nên cấp mỗi agent một API key/model riêng, hay dùng chung một client?
- **Các phương án đã cân nhắc:** (1) Mỗi agent một API key và model riêng biệt cho tách bạch; (2) một client Groq dùng chung, một model 8B cho cả 6 agent, mỗi agent gọi độc lập với prompt riêng.
- **Phương án đã chọn:** Phương án 2 - một `llm_client.py` dùng chung, singleton `Groq` client khởi tạo lazy có lock.
- **Lý do:** Ràng buộc ≤10B là ràng buộc theo model dùng trong từng lời gọi, không phải theo số lượng key/account (ghi rõ trong `architecture.md` mục 5). Dùng chung client giảm phức tạp quản lý key, đồng thời vẫn đảm bảo mỗi agent có đúng 1 lời gọi LLM thật độc lập, log riêng theo `agent_name` trong trace.
- **Bằng chứng quyết định phù hợp:** `logging/trace.jsonl` có 6 dòng log LLM riêng biệt cho mỗi case (một dòng mỗi agent), mỗi dòng đều ghi rõ `model=llama-3.1-8b-instant`, `provider=Groq`, đúng yêu cầu "real, non-mocked" theo `metadata.json`.

## 6. Một lỗi hoặc blocker đã xử lý

- **Triệu chứng/lỗi nguyên văn:** Khi gọi Groq API với tần suất cao (6 agent × nhiều case chạy song song qua `ThreadPoolExecutor`), một số lời gọi trả về lỗi chứa `"429"` / rate limit.
- **Lệnh hoặc bước tái hiện:** `python main.py` với `MAX_WORKERS = 2`, chạy đủ 50 case liên tiếp.
- **Nguyên nhân gốc:** Toàn bộ 6 agent dùng chung một API key/model, nên tổng số request/phút cao hơn nhiều so với chạy 1 agent đơn lẻ, trong khi Groq free tier có giới hạn rate limit theo phút.
- **Cách xử lý:** Thêm cơ chế retry trong `call_llm` (`src/llm_client.py`): tối đa 6 lần thử, phân biệt lỗi rate limit (`"429"` hoặc `"rate_limit"` trong message) để chờ lâu hơn (`8 * attempt` giây) so với lỗi tạm thời khác (`1.5 * attempt` giây), đồng thời log từng lần `attempt` thất bại vào trace để có thể truy vết.
- **Cách xác minh sau khi sửa:** Chạy lại `python main.py`, `logging/trace.jsonl` không còn dòng `error` treo mà không có lần `attempt` thành công theo sau; toàn bộ 50 file `output/EC_*.json` được ghi đầy đủ, `main.py` in `Done. 50 succeeded, 0 failed out of 50.`
- **Điều học được:** Khi nhiều agent dùng chung một tài nguyên API bên ngoài (đặc biệt chạy song song), retry với backoff phân biệt theo loại lỗi quan trọng hơn là chỉ tăng số worker; đồng thời cần log rõ từng lần `attempt` để phân biệt được "chậm do retry" với "lỗi thật không phục hồi được".

## 7. Hiểu biết về luồng end-to-end

1. `main.py` đọc toàn bộ `input/EC_*.json`, load `DataStore` một lần (9 CSV Olist), tạo `TraceLogger` (truncate `logging/trace.jsonl` đầu mỗi lần chạy), rồi chạy `coordinator.run_case` cho từng case qua `ThreadPoolExecutor` (2 worker song song).
2. Trong `run_case`, Coordinator tra `order` gốc theo `claimed_order_id`; nếu không có thì raise lỗi ngay, không đi tiếp các agent khác.
3. Bốn agent domain chạy độc lập trên cùng object `DataStore`: Customer Agent tra `customer_unique_id` và các order liên quan cùng khách; Order & Product Agent tra item/seller/product/category giữ nguyên thứ tự xuất hiện gốc trong CSV; Payment Agent đối soát tổng payment với tổng item + freight qua `calculations.compute_payment_reconciliation`; Delivery Agent tính variance giao hàng và variance handoff theo từng seller qua `calculations.compute_delivery_analysis`. Mỗi agent gọi LLM đúng 1 lần để sinh câu tóm tắt, log vào trace.
4. Policy Agent nhận toàn bộ evidence từ 4 agent trên, áp `EC_POLICY_V2` bằng các hàm deterministic trong `policy.py` theo đúng thứ tự ưu tiên đã hardcode (không đổi theo từng case), rồi gọi LLM một lần để sinh rationale giải thích quyết định đó cho trace — LLM không được phép tự đổi kết quả đã tính.
5. Coordinator gộp `evidence_ids` từ `evidence.py` (chỉ gồm ID dựng được từ dữ liệu đã truy xuất: order, item, payment, seller, policy), build object output đủ 9 nhóm field theo schema, rồi gọi Verifier Agent.
6. Verifier Agent chạy `verifier.validate` để kiểm limit mảng, khoảng `confidence`, evidence ID có thật trong `valid_item_keys`/`valid_payment_keys`/`valid_seller_ids`, `case_status` hợp lệ; sau đó gọi LLM một lần để tóm tắt tình trạng xác thực cho trace, và trả `(is_valid, issues)` về Coordinator.
7. `main.py` ghi `output/<case_id>.json` bất kể `is_valid` (có in cảnh báo `OK-WITH-WARNINGS` nếu có issue), rồi tổng hợp số case thành công/thất bại. `logging/trace.jsonl` và `logging/metadata.json` là hai artifact dùng để chứng minh lời gọi LLM là thật (Groq API, model 8B, không mock) cho toàn bộ 50 case × 6 agent.

## 8. Cam kết của thành viên

- [x] Nội dung báo cáo phản ánh đúng phần việc và mức hiểu của tôi.
- [x] Tôi có thể giải thích luồng end-to-end, không chỉ module mình phụ trách.
- [x] Tôi không ghi "đã chạy thành công" cho phần chưa được kiểm chứng.
- [x] Báo cáo không chứa `.env`, API key, token hoặc secret.
- [x] Báo cáo này không phải bản sao nguyên văn của báo cáo nhóm hoặc báo cáo thành viên khác.

**Họ và tên:** Dang Giap

**Ngày xác nhận:** 2026-08-05
