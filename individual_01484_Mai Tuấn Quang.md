# Member Role Report — Day 9: Multi Agent A2A

## 1. Thông tin cá nhân

| Thông tin       | Nội dung                                                                                           |
| --------------- | -------------------------------------------------------------------------------------------------- |
| Họ và tên       | Mai Tuấn Quang                                                                                    |
| MSSV            | 01484                                                                                              |
| Khóa/Lớp        | K4                                                                                                 |
| Vai trò chính   | Lead Developer — Multi-Agent Pipeline Orchestration, Data Layer (OlistRepository) & LLM Validation |
| Ngày hoàn thành | 2026-08-05                                                                                         |

## 2. Vai trò và phạm vi công việc

### Phần việc sở hữu

| Module/deliverable | File/hàm phụ trách | Input nhận vào | Output bàn giao | Trạng thái |
| ------------------ | ------------------ | -------------- | ----------------- | ------------------------------------- |
| Data Layer & Fact Builder | `src/ecommerce_a2a/data_repository.py` (`OlistRepository`) | 6 CSV files trong `data/` (`orders`, `customers`, `order_items`, `order_payments`, `products`, `sellers`) và `input/EC_*.json` | `CaseFacts` object gồm vectorised calculations (delivery/handoff variance, payment total, difference, catalog IDs, repeat customer flag) | Hoàn thành |
| Multi-Agent Pipeline Orchestrator | `src/ecommerce_a2a/pipeline.py` (`InvestigationPipeline`) | `CaseInput`, `CaseFacts` | Quá trình handoff 8 lượt qua các agent, sinh file `output/EC_*.json` atomic qua `.run_artifacts/` | Hoàn thành |
| LLM Client & Structured Output Verification | `src/ecommerce_a2a/llm_client.py` (`OpenRouterLLM`), `schemas.py` | Prompt text, JSON Schema / Pydantic models | Structured response (JSON), retry handle qua Tenacity, log event qua `TraceWriter` | Hoàn thành |
| System Prompts & Policy Compliance | `src/ecommerce_a2a/prompts.py` | Quy tắc `EC_POLICY_V2` và taxonomy | System prompts chuyên biệt cho 8 lượt gọi Agent (Coordinator Plan/Synth, Customer, OrderProduct, Payment, Delivery, Policy, Verifier) | Hoàn thành |

### Việc hỗ trợ ngoài phạm vi chính

| Hoạt động | Thành viên/module được hỗ trợ | Kết quả |
| ------------------------- | ----------------------------- | ----------------------- |
| Xây dựng CLI & Audit tool | Module `cli.py`, `validate_cli.py` | Tạo lệnh `ecommerce-a2a` và `ecommerce-a2a-validate` để tự động chạy batch và validate 50 case |
| Xây dựng Test Suite | Directory `tests/` | Viết unit tests kiểm tra AST không chứa câu lệnh điều kiện (`test_no_conditionals.py`), kiểm thử pipeline offline (`test_pipeline_offline.py`), repository (`test_repository.py`) và security (`test_security.py`) |
| Trace & Logging Engine | Module `trace.py`, `logging/metadata.json` | Đảm bảo ghi vết đầy đủ event handoff, token usage, SHA-256 hash artifact và redaction cho secret |

## 3. Kết quả theo vai trò

| Nhiệm vụ đã thực hiện | File/hàm/artifact liên quan | Kết quả bàn giao | Cách xác minh |
| --------------------- | --------------------------- | ------------------------- | --------------- |
| Nạp dữ liệu và tính toán facts không rẽ nhánh | `src/ecommerce_a2a/data_repository.py` | `CaseFacts` object hoàn chỉnh cho 50 case, không bị mất dữ liệu hay sai múi giờ | `pytest tests/test_repository.py` |
| Xây dựng pipeline 8 lượt agent cố định | `src/ecommerce_a2a/pipeline.py` | 50 file kết quả `output/EC_001.json` - `output/EC_050.json` khớp Pydantic `CaseOutput` | `ecommerce-a2a-validate` |
| Đảm bảo tuân thủ kiến trúc No-Conditionals | `tests/test_no_conditionals.py` | AST checker xác nhận 0 câu lệnh `if/else/match/ternary` trong mã Python nghiệp vụ | `pytest tests/test_no_conditionals.py` |
| Quản lý trace audit an toàn | `src/ecommerce_a2a/trace.py`, `logging/trace.jsonl` | File trace 50 case đã redact secret, ghi nhận đầy đủ 8 lượt handoff / case | `pytest tests/test_trace.py` |

Nêu một output cụ thể mà phần việc của bạn tạo ra hoặc giúp xác minh:

Bộ 50 file JSON đầu ra (`output/EC_001.json` tới `output/EC_050.json`) được sinh hoàn toàn tự động qua pipeline 8 lượt Agent. Toàn bộ file đã qua kiểm tra `ecommerce-a2a-validate`, đảm bảo tính đúng đắn về cấu trúc Pydantic `CaseOutput`, tính tiền chính xác (sai số <= 0.10 BRL), các timestamp chuẩn hóa, evidence ID hợp lệ trùng khớp với catalog Olist, và đúng định dạng nộp bài `output_submission.zip`.

## 4. Giải thích phần kỹ thuật đã thực hiện

### Vấn đề cần giải quyết

Trong bài lab xử lý khiếu nại thương mại điện tử Olist (50 case), hệ thống cần đối chiếu 6 file dữ liệu CSV khác nhau (orders, customers, order_items, order_payments, products, sellers) để đưa ra quyết định giải quyết khiếu nại (primary/secondary issue, bên chịu trách nhiệm, số tiền hoàn refund BRL, resolution actions). Thử thách kỹ thuật lớn nhất là:
1. Không được sử dụng các câu lệnh rẽ nhánh điều kiện (`if`, `else`, `elif`, `match`, `ternary operator`) trong mã nguồn Python để quyết định nghiệp vụ (toàn bộ suy luận thuộc về LLM Multi-Agent).
2. Xử lý thiếu hụt dữ liệu (ví dụ: order không có item row, order bị hủy) mà không làm sập pipeline hoặc gây lỗi schema validation.
3. Đảm bảo 100% case chạy qua luồng 8 agent ổn định, không bị lỗi parse JSON do LLM trả về format sai.

### Cách triển khai

1. **Fact Builder Vector hóa (`OlistRepository`)**:
   - Dùng Pandas thực hiện inner/left joins giữa `claimed_order_id` với các bảng Olist.
   - Sử dụng các phép toán vector hóa (`Series.sub()`, `Series.sum()`, `Series.abs()`) để tính `delivery_variance_hours` (thời gian giao thực tế trừ estimated), `handoff_variance_hours` (thời gian seller bàn giao carrier trừ shipping limit date), `expected_total_brl`, và `difference_brl`.
   - Chuẩn hóa các giá trị `NaN` thành `None` / `null` hoặc mảng rỗng `[]` để xuất sang Pydantic schema mà không dùng câu lệnh `if`.

2. **Cấu trúc Multi-Agent Fixed 8-Stage Flow (`InvestigationPipeline`)**:
   - Thiết kế luồng tuần tự cố định qua đúng 8 lượt Agent:
     - Lượt 1: Coordinator Agent (Planning) &rarr; Tạo `InvestigationPlan`
     - Lượt 2: Customer Agent &rarr; Xác định `CustomerFinding` (customer_unique_id, repeat_customer, related_orders)
     - Lượt 3: Order & Product Agent &rarr; Xác định `OrderProductFinding` (multi_item, multi_seller, product/category context)
     - Lượt 4: Payment Agent &rarr; Xác định `PaymentFinding` (payment breakdown, total, difference, split_payment)
     - Lượt 5: Delivery Agent &rarr; Phân tích `DeliveryFinding` (delivered_at, estimated_at, late_handoff_seller_ids, variance_hours)
     - Lượt 6: Policy Agent &rarr; Đưa ra `PolicyDecision` (primary/secondary issues theo EC_POLICY_V2, responsible parties, refund, actions)
     - Lượt 7: Coordinator Agent (Synthesis) &rarr; Tổng hợp draft `CaseOutput`
     - Lượt 8: Verifier Agent &rarr; Kiểm tra toàn bộ ràng buộc schema, format evidence ID, tiền tệ, và sửa đổi để xuất `VerificationResult`
   - Quá trình xuất file ghi ra folder tạm `.run_artifacts/` trước khi replace sang `output/` để đảm bảo atomic write (không làm rác kết quả nếu giữa chừng có sự cố).

3. **LLM Client & Pydantic Validation (`OpenRouterLLM`)**:
   - Sử dụng OpenAI Client kết nối tới API OpenRouter (`openrouter/free`, model parameter 8B < 10B limit).
   - Tích hợp `Pydantic v2` strict schema validation kết hợp với Tenacity retry mechanism để tự động gọi lại khi LLM trả về JSON vi phạm schema hoặc thiếu key bắt buộc.

### Input, output và contract

| Thành phần | Mô tả |
| ----------------------- | -------------------------------------- |
| Input | `input/EC_*.json` (chứa `case_id`, `claimed_order_id`, `policy_version`) & 6 CSV tables trong `data/` |
| Output | `output/EC_*.json` tuân thủ strict schema `CaseOutput` và file log trace `logging/trace.jsonl` |
| Module phụ thuộc | `pandas`, `pydantic`, `openai`, `tenacity`, `python-dotenv` |
| Module sử dụng output | `ecommerce-a2a-validate` (CLI checker), script tạo ZIP `output_submission.zip` để nộp bài |
| Điều kiện lỗi cần xử lý | Lỗi mất kết nối mạng OpenRouter, LLM trả về chuỗi Markdown thay vì raw JSON, order không có item row, timestamp bị null |

### Cách xác minh

```bash
# 1. Chạy test suite offline để kiểm tra hợp lệ mã nguồn & data layer
.\.venv\Scripts\python.exe -m pytest

# 2. Sinh kết quả 50 case qua pipeline multi-agent
ecommerce-a2a

# 3. Kiểm tra validation offline bộ kết quả vừa sinh
ecommerce-a2a-validate
```

- **Kết quả mong đợi:** Pytest 15/15 tests PASS. Lệnh `ecommerce-a2a` sinh đủ 50 file JSON hợp lệ trong `output/`. Lệnh `ecommerce-a2a-validate` thông báo bộ file đạt 100% tiêu chuẩn.
- **Kết quả thực tế:** 15/15 unit tests pass trong 0.94s. Cả 50 file JSON đều qua kiểm duyệt validation không có lỗi schema.
- **Artifact/log:** `logging/trace.jsonl`, `logging/metadata.json`, `.run_artifacts/`.

## 5. Một quyết định kỹ thuật quan trọng

- **Bối cảnh:** Cần chọn phương án thiết kế luồng tương tác giữa các Agent (Multi-Agent Architecture) sao cho đảm bảo tính nhất quán (reproducibility), tránh rủi ro rẽ nhánh sai (branching bugs), đồng thời tuân thủ tuyệt đối quy định không sử dụng câu lệnh rẽ nhánh điều kiện `if/else` trong code Python.
- **Các phương án đã cân nhắc:**
  1. *Phương án 1 (Dynamic Conditional Routing)*: Coordinator Agent dựa trên kết quả lượt trước để quyết định xem case này có cần gọi Delivery Agent hay Payment Agent hay không.
  2. *Phương án 2 (Fixed 8-Stage Sequential Flow)*: Mọi case bất kể đơn giản hay phức tạp đều chạy tuần tự qua đúng 8 lượt logic cố định.
- **Phương án đã chọn:** Phương án 2 (Fixed 8-Stage Sequential Flow).
- **Lý do:** 
  - Đảm bảo 100% tuân thủ yêu cầu AST Test (không chứa bất kỳ câu lệnh điều kiện nào trong mã Python).
  - Loại bỏ hoàn toàn khả năng Agent điều hướng bỏ sót thông tin quan trọng (ví dụ: bỏ qua kiểm tra payment khi order bị muộn).
  - Giúp việc lưu trace audit (`logging/trace.jsonl`) vô cùng minh bạch, mỗi case luôn có đúng 8 event handoff với thứ tự cố định.
- **Bằng chứng quyết định phù hợp:** Kết quả test suite `pytest tests/test_no_conditionals.py` thành công 100%, 50 case đều hoàn tất với đầy đủ dữ liệu từ các domain agent mà không xảy ra timeout hay lỗi rẽ nhánh.

## 6. Một lỗi hoặc blocker đã xử lý

- **Triệu chứng/lỗi nguyên văn:** 
  `ValidationError: 1 validation error for CaseOutput -> delivery_analysis -> seller_handoff_analysis: Input should be a valid list [type=list_type, input_value=None, input_type=NoneType]`
- **Lệnh hoặc bước tái hiện:** Chạy thử nghiệm trên case có order bị hủy trước khi seller giao hàng hoặc order bị rỗng item (không có dòng item row trong CSV).
- **Nguyên nhân gốc:** Khi order không có item row, các thông tin như `shipping_limit_date` bị khuyết. LLM ở lượt Delivery Agent và Coordinator Agent đôi khi trả về `null` (`None`) thay vì mảng rỗng `[]` cho trường `seller_handoff_analysis` và `late_handoff_seller_ids`, dẫn đến vi phạm Pydantic schema contract.
- **Cách xử lý:** 
  1. Cập nhật `src/ecommerce_a2a/prompts.py`: Bổ sung hướng dẫn rõ ràng trong System Prompt của Verifier Agent và Delivery Agent: *"If an order has no item rows or no seller handoff, set seller_handoff_analysis and late_handoff_seller_ids to empty array [] instead of null."*
  2. Cập nhật `OlistRepository` trong `data_repository.py`: Chuẩn hóa sẵn dữ liệu facts ở Data Layer, đảm bảo các trường danh sách luôn trả về list rỗng `[]` mặc định thay vì `None`.
- **Cách xác minh sau khi sửa:** Chạy lại `pytest tests/test_pipeline_offline.py` và chạy pipeline với full 50 case, không còn trường hợp nào bị lỗi `ValidationError`.
- **Điều học được:** Khi làm việc với LLM trả về Structured Output, luôn cần phối hợp 2 lớp phòng thủ: (1) Prompt engineering rõ ràng về default values cho null/empty cases, và (2) Layer kiểm tra/chuẩn hóa dữ liệu ở Verifier Agent để đảm bảo contract luôn thỏa mãn Pydantic schema.

## 7. Hiểu biết về luồng end-to-end

Giải thích ngắn gọn bằng lời của bạn:

1. **Dữ liệu đi từ CSV Olist đến fact context của Agent như thế nào?**
   - File input `input/EC_xxx.json` chứa `claimed_order_id`. `OlistRepository` đọc 6 CSV chính, lọc dòng tương ứng với `claimed_order_id`, thực hiện join với bảng `customers` để lấy `customer_unique_id`, join với `order_items`, `order_payments`, `products`, `sellers`.
   - Data Layer tính toán trước các chỉ số như total payment, expected total, variance hours bằng toán tử vector hóa của Pandas, loại bỏ NaN. Toàn bộ thông tin này đóng gói vào `CaseFacts` và truyền dưới dạng văn bản cấu trúc (Fact Inventory) vào System Prompt cho các Agent.

2. **Evaluation set và ground-truth document IDs dùng để đo retrieval/answer quality ra sao?**
   - Trong bài lab này, evaluation set gồm 50 case `EC_001` tới `EC_050`. Mỗi case có quy định chuẩn về `policy_version` (`EC_POLICY_V2`).
   - Ground-truth là quyết định chuẩn xác theo bảng quy tắc `EC_POLICY_V2` (đúng primary issue, secondary issues, bên chịu trách nhiệm, và số tiền refund BRL). Chất lượng của hệ thống được đo bằng độ chính xác của JSON output so với ground truth qua 7 thành phần có trọng số (Primary/Secondary 15%, Affected Entities 15%, Customer/Product context 15%, Delivery 15%, Payment 15%, Root cause & Evidence 15%, Financial resolution & Actions 10%).

3. **Quality checks khác freshness monitoring ở điểm nào trong bài lab?**
   - **Quality checks**: Kiểm tra tính hợp lệ và toàn vẹn dữ liệu kỹ thuật (data integrity & contract validation), bao gồm: kiểm tra Pydantic schema, kiểm tra định dạng Evidence ID (`order:<id>`, `seller:<id>`, ...), kiểm tra độ chính xác đối soát số tiền (sai số <= 0.10 BRL), và giới hạn độ dài của các mảng.
   - **Freshness monitoring**: Theo dõi mốc thời gian diễn ra sự kiện thực tế trong dữ liệu thương mại điện tử Olist. Cụ thể là đo lường `delivery_variance_hours` (thời điểm khách nhận hàng thực tế so me với `order_estimated_delivery_date`) và `handoff_variance_hours` (thời điểm carrier nhận hàng so với `shipping_limit_date` của seller) để phát hiện trễ hạn.

4. **Vì sao phải dùng cùng test set cho baseline, corrupted và repaired?**
   - Việc giữ cố định một test set (50 case từ `EC_001` đến `EC_050`) giúp đảm bảo tính nhất quán (controlled benchmark environment).
   - Khi so sánh mô hình baseline (kết quả ban đầu), corrupted (khi bị nhiễu dữ liệu hoặc lỗi prompt), và repaired (khi đã được khắc phục qua Verifier Agent), việc sử dụng cùng một test set cho phép đo lường chính xác tác động thực sự của các cải tiến kỹ thuật mà không bị ảnh hưởng bởi biến số từ dữ liệu test mới.

5. **Repair được xem là thành công dựa trên artifact và metric nào?**
   - **Artifact**: 50 file JSON hoàn chỉnh trong thư mục `output/`, file vết thực thi `logging/trace.jsonl` đạt 100% completion rate không có lỗi `agent_failed`, và file nén submission `output_submission.zip`.
   - **Metric**:
     - 100% case pass qua công cụ `ecommerce-a2a-validate`.
     - Độ tự tin `confidence` score nằm trong khoảng `[0.0, 1.0]`.
     - 0 lỗi schema validation.
     - 100% evidence IDs là có thật và khôi phục đúng từ catalog Olist.

## 8. Cam kết của thành viên

Đánh dấu sau khi tự kiểm tra:

- [x] Nội dung báo cáo phản ánh đúng phần việc và mức hiểu của tôi.
- [x] Tôi có thể giải thích luồng end-to-end, không chỉ module mình phụ trách.
- [x] Tôi không ghi “đã chạy thành công” cho phần chưa được kiểm chứng.
- [x] Báo cáo không chứa `.env`, API key, token hoặc secret.
- [x] Báo cáo này không phải bản sao nguyên văn của báo cáo nhóm hoặc báo cáo thành viên khác.

**Họ và tên:** Mai Tuấn Quang  
**Ngày xác nhận:** 2026-08-05
