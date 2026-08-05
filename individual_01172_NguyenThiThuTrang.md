# Member Role Report — Day 9: Multi Agent A2A

## 1. Thông tin cá nhân

| Thông tin       | Nội dung                                                                        |
| --------------- | ------------------------------------------------------------------------------- |
| Họ và tên       | Nguyễn Thị Thu Trang                                                            |
| MSSV            | 2A202601172                                                                     |
| Khóa/Lớp        | K4                                                                              |
| Vai trò chính   | Xây dựng và kiểm chứng mô hình Qwen Local, agent orchestration và pipeline test |
| Ngày hoàn thành | 2026-08-05                                                                      |

## 2. Vai trò và phạm vi công việc

### Phần việc sở hữu

| Module/deliverable                   | File/hàm phụ trách                                                                          | Input nhận vào                                                | Output bàn giao                                                                      | Trạng thái |
| ------------------------------------ | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------ | ---------- |
| Cấu hình model Qwen và runtime local | `shared/constants.py`, `services/model_client.py`                                           | Thông tin model, giới hạn tham số, runtime, prompt generation | Model name, parameter size, framework, runtime được khai báo rõ và dùng bởi pipeline | Hoàn thành |
| Lazy local inference client          | `services/model_client.py`: `QwenModelClient`, `generate`                                   | Một sequence messages theo OpenAI-style                       | Chuỗi text sinh ra từ local Qwen, không tải model cho đến khi có yêu cầu             | Hoàn thành |
| Orchestration case-level             | `agents/coordinator_agent.py`: `CoordinatorAgent.handle_case`                               | `case_id`, `claimed_order_id`, `policy_version`               | Kết quả structured output cuối cùng cho một case                                     | Hoàn thành |
| Entry-point xử lý batch              | `run_all.py`                                                                                | Thư mục `input/`, `output/`, `trace.jsonl`                    | Batch chạy 50 case, ghi output và trace                                              | Hoàn thành |
| Kiểm thử cấu hình model và pipeline  | `tests/test_model_config.py`, `tests/test_pipeline_offline.py`, `tests/test_integration.py` | Cấu hình code + input dữ liệu thực + repo validation          | Các assertion đảm bảo model, metadata, pipeline và end-to-end output hợp lệ          | Hoàn thành |

### Việc hỗ trợ ngoài phạm vi chính

| Hoạt động                                             | Thành viên/module được hỗ trợ               | Kết quả                                                                                                                   |
| ----------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Đồng bộ hóa kiến trúc repo với implementation thực tế | `architecture.md`, `agents/*`, `services/*` | Mô tả pipeline sửa lại để phản ánh đúng fixed-flow coordinator-driven, không còn nhầm lẫn với mô hình 8-agent LLM độc lập |
| Đặt chuẩn local runtime theo Qwen                     | `shared/constants.py`, `metadata.json`      | Metadata và config nhất quán với runtime local, tránh nhầm lẫn OpenRouter trong docs đầu bài                              |
| Xác nhận test offline và end-to-end                   | `tests/`                                    | Đảm bảo nhóm có bằng chứng kiểm thử trước khi công bố output                                                              |

## 3. Kết quả theo vai trò

| Nhiệm vụ đã thực hiện                | File/hàm/artifact liên quan      | Kết quả bàn giao                                                                                                                                  | Cách xác minh                                                      |
| ------------------------------------ | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| Định nghĩa model Qwen trong source   | `shared/constants.py`            | `MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"`, `MODEL_PARAMETER_SIZE_BILLION = 1.54`, `MODEL_FRAMEWORK = "transformers"`, `MODEL_RUNTIME = "local"` | `tests/test_model_config.py`                                       |
| Tạo lazy client cho local generation | `services/model_client.py`       | Không tải trọng lượng model khi chưa cần; có kiểm tra rỗng input và xử lý model load từ `transformers`                                            | `test_model_client_rejects_empty_messages_without_loading_weights` |
| Xây agent orchestration              | `agents/coordinator_agent.py`    | `CoordinatorAgent.handle_case()` điều phối `customer -> order_product -> delivery -> payment -> policy -> verifier` cho từng case                 | `tests/test_integration.py`                                        |
| Chạy pipeline offline                | `tests/test_pipeline_offline.py` | Pipeline viết output vào staging path theo 4 logical handoffs, không cần network                                                                  | `pytest -q tests/test_pipeline_offline.py`                         |
| Kiểm tra end-to-end với case thật    | `tests/test_integration.py`      | EC_001..EC_005 khớp expected issue, refund, actions và schema                                                                                     | `pytest -q tests/test_integration.py`                              |

Một artifact cụ thể cho phần việc của tôi là `metadata.json` và `logging/metadata.json`, cùng với bộ test `tests/test_model_config.py` và `tests/test_integration.py`. Những file này chứng minh model được khai báo rõ trong source, không gắn vào `.env`, và pipeline có thể chạy mô phỏng offline mà vẫn tạo output hợp lệ.

## 4. Giải thích phần kỹ thuật đã thực hiện

### Vấn đề cần giải quyết

Trong repo này, cần một implementation có thể chạy được độc lập, ổn định và dễ kiểm chứng. Nếu đặt model quá nặng hoặc phụ thuộc vào API cloud thì test sẽ khó lặp lại, còn nếu không đặt cấu hình model rõ nguồn thì metadata và runtime sẽ không khớp với code. Vì vậy, phần việc của tôi tập trung vào việc chuẩn hóa model Qwen local, tạo client tải lười và làm cho pipeline testable ở môi trường offline.

### Cách triển khai

Tôi triển khai theo hướng giữ model configuration trong source code, không nhúng vào `.env`, và giữ runtime local để phép kiểm thử dễ dàng hơn. `QwenModelClient` chỉ tải weights khi `generate()` được gọi, nên test không cần chạy infer trên GPU/CPU nặng. Trong khi đó, `CoordinatorAgent` dùng một đường xử lý fixed flow, nhận case từ `input/`, gọi các agent domain theo thứ tự và trả ra output đã được validate bởi verifier.

### Input, output và contract

| Thành phần              | Mô tả                                                                                                               |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Input                   | `case_id`, `claimed_order_id`, `policy_version` từ `input/EC_xxx.json` và các repository Olist trong `data/`        |
| Output                  | `dict` structured output theo schema `CaseOutput`, được ghi dưới `output/EC_xxx.json`                               |
| Module phụ thuộc        | `shared/constants.py`, `services/model_client.py`, `agents/coordinator_agent.py`, `services/*`, `shared/schemas.py` |
| Module sử dụng output   | `run_all.py` và `services/output_writer.py`                                                                         |
| Điều kiện lỗi cần xử lý | Empty prompt/messages, model dependency missing, pipeline contract drift, metadata không khớp source config         |

### Cách xác minh

```powershell
python -m pytest -q tests/test_model_config.py tests/test_pipeline_offline.py tests/test_integration.py
```

- **Kết quả mong đợi:** các test kiểm tra model declaration, metadata consistency, offline fixed-flow và end-to-end issue selection đều pass.
- **Kết quả thực tế:** terminal trả về exit code `0`, nghĩa là các test trên đã pass trong môi trường hiện tại.
- **Artifact/log:** `metadata.json`, `logging/metadata.json`, `tests/test_model_config.py`, `tests/test_pipeline_offline.py`, `tests/test_integration.py`.

## 5. Một quyết định kỹ thuật quan trọng

- **Bối cảnh:** Cần một model đủ nhẹ để chạy local, không vượt 10B parameter, đồng thời vẫn có thể kiểm thử offline và giữ độ reproducible.
- **Các phương án đã cân nhắc:** (1) dùng model cloud OpenRouter như mô tả trên docs cũ; (2) dùng local Qwen nhỏ và deterministic; (3) dùng model nặng hơn cho chất lượng nhưng tăng tải test.
- **Phương án đã chọn:** Dùng `Qwen/Qwen2.5-1.5B-Instruct` với `do_sample=False`, `enable_thinking=False` và runtime local.
- **Lý do:** Đây là lựa chọn cân bằng giữa độ phù hợp với giới hạn 10B, khả năng chạy nhanh trên máy local, và khả năng test ổn định, không phụ thuộc API key hay network.
- **Bằng chứng quyết định phù hợp:** `tests/test_model_config.py` xác nhận `MODEL_PARAMETER_SIZE_BILLION <= 10` và `metadata.json` khớp với `MODEL_NAME`, `framework` và `runtime`.

## 6. Một lỗi hoặc blocker đã xử lý

- **Triệu chứng/lỗi nguyên văn:** `QwenModelClient.generate([])` hoặc việc cố tải model khi chưa có message sẽ gây lỗi không rõ ràng hoặc ép code đi vào tiến trình inference không cần thiết.
- **Lệnh hoặc bước tái hiện:** Chạy test `test_model_client_rejects_empty_messages_without_loading_weights`.
- **Nguyên nhân gốc:** Client đang không có guard ở đầu vào; model load và tokenization được thực hiện ngay khi `generate()` được gọi mà không kiểm tra `messages` trước.
- **Cách xử lý:** Thêm validation `if not messages: raise ValueError("messages must not be empty")` và giữ việc load model lười (`lazy load`) để test có thể chạy ngay cả khi không có weights hoặc GPU.
- **Cách xác minh sau khi sửa:** Test `test_model_client_rejects_empty_messages_without_loading_weights` pass, đồng thời metadata và pipeline config vẫn giữ đúng model local.
- **Điều học được:** Với các project multi-agent, quyết định model/infra không chỉ là vấn đề chất lượng mà còn là vấn đề reproducibility và testability.

## 7. Hiểu biết về luồng end-to-end

1. `input/EC_xxx.json` được runner đọc, lấy `claimed_order_id` và truyền vào `CoordinatorAgent`.
2. `CoordinatorAgent` gọi các domain agents theo thứ tự cố định: customer → order/product → delivery → payment → policy → verifier.
3. Mỗi agent dựa trên repository và dữ liệu CSV để tạo structured facts, không cần network cho phần deterministic.
4. `PolicyAgent` quyết định primary issue, refund và action theo `EC_POLICY_V2`; `VerifierAgent` là hard gate cuối để chặn output không hợp lệ.
5. Nếu toàn bộ check pass, output được ghi ra `output/EC_xxx.json`; trace được ghi ở `trace.jsonl` và metadata được cập nhật trong `metadata.json`.

**Câu trả lời:**

Trong repo này, luồng end-to-end không phải là “đẩy text qua nhiều agent LLM theo kiểu free-form”, mà là một pipeline cố định: case input → structured facts → policy decision → verifier gate → output JSON. Chính vì thế, sự hiểu biết của tôi tập trung vào `CoordinatorAgent`, `shared/constants.py`, `services/model_client.py`, và các test xác nhận rằng pipeline không chỉ chạy được mà còn chạy đúng contract và đúng runtime model.

## 8. Cam kết của thành viên

- [x] Nội dung báo cáo phản ánh đúng phần việc và mức hiểu của tôi.
- [x] Tôi có thể giải thích luồng end-to-end, không chỉ module mình phụ trách.
- [x] Tôi không ghi “đã chạy thành công” cho phần chưa được kiểm chứng.
- [x] Báo cáo không chứa `.env`, API key, token hoặc secret.
- [x] Báo cáo này không phải bản sao nguyên văn của báo cáo nhóm hoặc báo cáo thành viên khác.

**Họ và tên:** Nguyễn Thị Thu Trang

**Ngày xác nhận:** 2026-08-05
