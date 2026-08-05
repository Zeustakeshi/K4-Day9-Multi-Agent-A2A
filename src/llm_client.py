"""Shared LLM client used by all 6 agents.

Single Groq API key/model shared across agents - the ≤10B constraint is a
per-model constraint, not a per-key constraint (see project discussion).
"""

from __future__ import annotations

import os
import threading
import time

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "llama-3.1-8b-instant"  # 8B parameters
MODEL_PARAM_COUNT = "8B"
PROVIDER = "Groq"

_client: Groq | None = None
_client_lock = threading.Lock()


def get_client() -> Groq:
    global _client
    if _client is None:
        with _client_lock:
            if _client is None:
                api_key = os.getenv("GROQ_API_KEY")
                if not api_key:
                    raise RuntimeError("Thieu GROQ_API_KEY trong .env")
                _client = Groq(api_key=api_key)
    return _client


def call_llm(
    agent_name: str,
    system_prompt: str,
    user_prompt: str,
    trace_logger=None,
    case_id: str | None = None,
    temperature: float = 0.0,
    max_retries: int = 6,
) -> str:
    client = get_client()

    last_error: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content
            if trace_logger:
                trace_logger.log(
                    case_id=case_id,
                    agent=agent_name,
                    model=MODEL_NAME,
                    provider=PROVIDER,
                    attempt=attempt,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    response=content,
                )
            return content
        except Exception as exc:  # noqa: BLE001 - retry on any transient API error
            last_error = exc
            if trace_logger:
                trace_logger.log(
                    case_id=case_id,
                    agent=agent_name,
                    model=MODEL_NAME,
                    provider=PROVIDER,
                    attempt=attempt,
                    error=str(exc),
                )
            is_rate_limit = "429" in str(exc) or "rate_limit" in str(exc).lower()
            wait = 8 * attempt if is_rate_limit else 1.5 * attempt
            time.sleep(wait)

    raise RuntimeError(f"LLM call failed after {max_retries} attempts: {last_error}")
