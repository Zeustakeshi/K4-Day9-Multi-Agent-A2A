"""Test hạ tầng gọi LLM (common/llm_client.py) — dùng mock, không tốn quota thật."""

import json
from unittest.mock import MagicMock, patch

import pytest

from common.llm_client import AGENT_MODEL, LLMCallError, _extract_json, _parse_json, call_agent


def _fake_response(content: str, prompt_tokens=10, completion_tokens=5):
    msg = MagicMock()
    msg.content = content
    choice = MagicMock()
    choice.message = msg
    choice.finish_reason = "stop"
    usage = MagicMock()
    usage.prompt_tokens = prompt_tokens
    usage.completion_tokens = completion_tokens
    resp = MagicMock()
    resp.choices = [choice]
    resp.usage = usage
    return resp


def test_parse_json_direct():
    assert _parse_json('{"a": 1}') == {"a": 1}


def test_parse_json_fallback_extracts_from_markdown_fence():
    raw = '```json\n{"a": 1, "b": [1,2]}\n```'
    assert _parse_json(raw) == {"a": 1, "b": [1, 2]}


def test_extract_json_raises_when_no_json_present():
    with pytest.raises(ValueError):
        _extract_json("no json here at all")


@patch("common.llm_client.get_client")
def test_call_agent_success_returns_parsed_and_meta(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.return_value = _fake_response('{"ok": true}')
    mock_get_client.return_value = client

    result, meta = call_agent("system", {"x": 1}, "test_agent")

    assert result == {"ok": True}
    assert meta["status"] == "OK"
    assert meta["model_used"] == AGENT_MODEL
    call_kwargs = client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == AGENT_MODEL
    assert call_kwargs["temperature"] == pytest.approx(0.1)
    assert call_kwargs["response_format"] == {"type": "json_object"}


@patch("common.llm_client.get_client")
def test_call_agent_retries_then_succeeds(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.side_effect = [
        Exception("429 rate limited"),
        _fake_response('{"ok": true}'),
    ]
    mock_get_client.return_value = client

    result, meta = call_agent("system", {}, "test_agent", max_retries=1)

    assert result == {"ok": True}
    assert client.chat.completions.create.call_count == 2


@patch("common.llm_client.get_client")
def test_call_agent_disables_response_format_on_structured_outputs_error(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.side_effect = [
        Exception("model does not support feature: structured-outputs"),
        _fake_response('{"ok": true}'),
    ]
    mock_get_client.return_value = client

    result, _ = call_agent("system", {}, "test_agent", max_retries=1)

    assert result == {"ok": True}
    second_call_kwargs = client.chat.completions.create.call_args_list[1].kwargs
    assert "response_format" not in second_call_kwargs


@patch("common.llm_client.get_client")
def test_call_agent_raises_after_exhausting_retries(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.side_effect = Exception("persistent failure")
    mock_get_client.return_value = client

    with pytest.raises(LLMCallError):
        call_agent("system", {}, "test_agent", max_retries=1)

    assert client.chat.completions.create.call_count == 2


@patch("common.llm_client.get_client")
def test_call_agent_treats_empty_content_as_retryable_error(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.side_effect = [
        _fake_response(None),
        _fake_response('{"ok": true}'),
    ]
    mock_get_client.return_value = client

    result, _ = call_agent("system", {}, "test_agent", max_retries=1)
    assert result == {"ok": True}
