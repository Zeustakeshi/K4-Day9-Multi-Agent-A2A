"""Hạ tầng gọi OpenRouter (OpenAI SDK) — dùng chung cho toàn bộ 6 agent LLM.

Không có logic nghiệp vụ nào ở đây: chỉ gọi API, retry khi lỗi/timeout/429,
và parse JSON trả về (kèm fallback trích JSON bằng regex khi cần).
"""

import json
import os
import re
import threading
import time

from openai import OpenAI

# Yêu cầu đề: tên model PHẢI khai báo cứng trong code (không chỉ trong .env) — dùng
# làm giá trị mặc định hardcode ở đây; AGENT_MODEL env var (nếu có) cho phép đổi model
# lúc chạy mà không cần sửa code.
# Mặc định llama-3.1-8b-instant qua Groq, dùng chung cho cả 7 agent (≤10B tham số).
AGENT_MODEL_DEFAULT = "llama-3.1-8b-instant"
AGENT_MODEL = os.environ.get("AGENT_MODEL", AGENT_MODEL_DEFAULT)

_client: OpenAI | None = None

# Throttle hạ tầng: giãn cách tối thiểu giữa 2 lần GỌI API bất kỳ (kể cả giữa các
# thread song song ở phase 2 fan-out) để tránh dồn request gây 429 — không phải logic
# nghiệp vụ, chỉ là quản lý nhịp gọi API giống retry/timeout. Cấu hình qua
# LLM_MIN_INTERVAL_SECONDS trong .env, mặc định 0 (tắt) nếu không set.
_throttle_lock = threading.Lock()
_last_call_at = 0.0


def _throttle() -> None:
    min_interval = float(os.environ.get("LLM_MIN_INTERVAL_SECONDS", 0))
    if min_interval <= 0:
        return
    global _last_call_at
    with _throttle_lock:
        wait = _last_call_at + min_interval - time.time()
        if wait > 0:
            time.sleep(wait)
        _last_call_at = time.time()


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(
            base_url=os.environ["OPENROUTER_BASE_URL"],
            api_key=os.environ["OPENROUTER_API_KEY"],
        )
    return _client


def _extract_json(raw: str) -> dict:
    """Fallback: khi json.loads() trực tiếp thất bại, tìm khối {...} ngoài cùng."""
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        raise ValueError(f"Không tìm thấy JSON object trong output LLM: {raw[:500]}")
    return json.loads(match.group(0))


def _parse_json(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return _extract_json(raw)


class LLMCallError(Exception):
    pass


_RETRY_AFTER_PATTERN = re.compile(r"reset after (?:(\d+)m\s*)?(\d+(?:\.\d+)?)s")


def _retry_after_seconds(error_text: str) -> float | None:
    """Đọc gợi ý thời gian chờ từ message lỗi 429 dạng "reset after 1m 4s" / "reset
    after 32s" (provider GitHub Models trả kèm trong body lỗi). Đây là parse hạ tầng
    thuần tuý trên message lỗi API, không phải logic nghiệp vụ — dùng để backoff đúng
    thời gian provider yêu cầu thay vì đoán mù bằng exponential backoff cố định, tránh
    retry dồn dập vào đúng lúc vẫn còn bị rate-limit.
    """
    match = _RETRY_AFTER_PATTERN.search(error_text)
    if not match:
        return None
    minutes = int(match.group(1)) if match.group(1) else 0
    seconds = float(match.group(2))
    return minutes * 60 + seconds


def call_agent(
    system_prompt: str,
    user_payload: dict,
    agent_name: str,
    max_retries: int | None = None,
) -> tuple[dict, dict]:
    """Gọi 1 agent LLM. Trả về (parsed_json, meta) — meta chứa token/duration/model.

    Retry ở tầng hạ tầng cho lỗi API/timeout/429/JSON không parse được.
    KHÔNG chứa bất kỳ logic nghiệp vụ nào — chỉ gọi API và parse output.
    """
    client = get_client()
    if max_retries is None:
        max_retries = int(os.environ.get("LLM_MAX_RETRIES", 1))

    temperature = float(os.environ.get("LLM_TEMPERATURE", 0.1))
    max_tokens = int(os.environ.get("LLM_MAX_TOKENS", 2000))
    timeout = float(os.environ.get("LLM_TIMEOUT_SECONDS", 60))

    last_error: Exception | None = None
    attempts = max_retries + 1
    # Một số provider/model trên OpenRouter (vd Novita-hosted ling-3.0-flash) trả 400
    # khi gửi response_format json_object ("does not support feature: structured-outputs").
    # Hạ tầng tự phát hiện và tắt response_format cho các lần gọi sau — đây là xử lý
    # tương thích API, không phải logic nghiệp vụ.
    # LLM_USE_JSON_MODE=false: tắt hẳn response_format ngay từ đầu. Cần cho Ollama +
    # một số model (đã verify: gemma3:4b qua Ollama JSON-mode bị lỗi grammar-constrained
    # decoding, model ECHO NGUYÊN VĂN input JSON thay vì tính toán — không lỗi API nên
    # cơ chế phát hiện theo exception phía trên không bắt được; model vẫn tính đúng khi
    # tắt response_format, chỉ bọc thêm ```json fences mà _parse_json đã tự xử lý).
    use_response_format = os.environ.get("LLM_USE_JSON_MODE", "true").lower() != "false"

    for attempt in range(attempts):
        _throttle()
        start = time.time()
        try:
            kwargs = dict(
                model=AGENT_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": json.dumps(user_payload, ensure_ascii=False),
                    },
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=timeout,
            )
            if use_response_format:
                kwargs["response_format"] = {"type": "json_object"}
            response = client.chat.completions.create(**kwargs)
            duration_ms = int((time.time() - start) * 1000)
            raw = response.choices[0].message.content
            if not raw:
                raise ValueError(
                    f"LLM trả content rỗng (finish_reason="
                    f"{response.choices[0].finish_reason}) — có thể do max_tokens quá thấp"
                )
            parsed = _parse_json(raw)
            usage = getattr(response, "usage", None)
            meta = {
                "agent": agent_name,
                "model_used": AGENT_MODEL,
                "prompt_tokens": getattr(usage, "prompt_tokens", None) if usage else None,
                "completion_tokens": getattr(usage, "completion_tokens", None) if usage else None,
                "duration_ms": duration_ms,
                "status": "OK",
                "attempt": attempt + 1,
            }
            return parsed, meta
        except Exception as exc:  # noqa: BLE001 — hạ tầng retry cho MỌI lỗi API/parse
            last_error = exc
            error_text = str(exc)
            if "structured-outputs" in error_text or "response_format" in error_text:
                use_response_format = False
            if attempt < attempts - 1:
                retry_after = _retry_after_seconds(error_text)
                if retry_after is not None:
                    # Provider tự báo thời gian reset rate limit (vd "reset after 1m 4s")
                    # — đợi đúng thời gian đó (+1s đệm) thay vì backoff cố định quá ngắn.
                    time.sleep(retry_after + 1)
                else:
                    time.sleep(min(2**attempt, 10))
                continue

    duration_ms = int((time.time() - start) * 1000)
    meta = {
        "agent": agent_name,
        "model_used": AGENT_MODEL,
        "duration_ms": duration_ms,
        "status": "FAILED",
        "error": str(last_error),
        "attempt": attempts,
    }
    raise LLMCallError(f"{agent_name} failed after {attempts} attempts: {last_error}") from last_error
