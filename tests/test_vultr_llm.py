"""Stubbed unit tests for Vultr / OpenAI-compatible LLM wiring.

No live VULTR_INFERENCE_API_KEY. Chat completions are mocked.
"""

from __future__ import annotations

import json
import os
from types import SimpleNamespace

import pytest

# Ensure dotenv/agent imports do not require a real key.
os.environ.pop("VULTR_INFERENCE_API_KEY", None)
os.environ.pop("GEMINI_API_KEY", None)
os.environ.pop("GOOGLE_API_KEY", None)


@pytest.fixture(autouse=True)
def _reset_llm_state(monkeypatch: pytest.MonkeyPatch):
    import llm_client
    import agent as agent_mod

    monkeypatch.delenv("VULTR_INFERENCE_API_KEY", raising=False)
    monkeypatch.delenv("AEROSYNC_LLM_MODEL", raising=False)
    monkeypatch.delenv("VULTR_INFERENCE_MODEL", raising=False)
    monkeypatch.delenv("VULTR_INFERENCE_BASE_URL", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    llm_client.reset_client()
    agent_mod._SESSION_MESSAGES.clear()
    yield
    llm_client.reset_client()
    agent_mod._SESSION_MESSAGES.clear()


def test_default_model_is_catalog_1214():
    from llm_client import DEFAULT_MODEL, get_llm_model

    assert DEFAULT_MODEL == "deepseek-v4.1-flash-1214"
    assert get_llm_model() == "deepseek-v4.1-flash-1214"


def test_model_env_aerosync_preferred(monkeypatch: pytest.MonkeyPatch):
    from llm_client import get_llm_model

    monkeypatch.setenv("VULTR_INFERENCE_MODEL", "deepseek-v4.1-flash-1214:free")
    monkeypatch.setenv("AEROSYNC_LLM_MODEL", "custom-model-id")
    assert get_llm_model() == "custom-model-id"


def test_model_env_vultr_fallback(monkeypatch: pytest.MonkeyPatch):
    from llm_client import get_llm_model

    monkeypatch.setenv("VULTR_INFERENCE_MODEL", "deepseek-v4.1-flash-1214:free")
    assert get_llm_model() == "deepseek-v4.1-flash-1214:free"


def test_missing_vultr_key_raises(monkeypatch: pytest.MonkeyPatch):
    from llm_client import get_openai_client, reset_client

    reset_client()
    with pytest.raises(RuntimeError, match="VULTR_INFERENCE_API_KEY"):
        get_openai_client()


def test_gemini_keys_are_not_accepted(monkeypatch: pytest.MonkeyPatch):
    from llm_client import get_inference_api_key, get_openai_client, reset_client

    monkeypatch.setenv("GEMINI_API_KEY", "legacy-gemini")
    monkeypatch.setenv("GOOGLE_API_KEY", "legacy-google")
    assert get_inference_api_key() is None
    reset_client()
    with pytest.raises(RuntimeError, match="VULTR_INFERENCE_API_KEY"):
        get_openai_client()


def test_base_url_default_and_override(monkeypatch: pytest.MonkeyPatch):
    from llm_client import DEFAULT_BASE_URL, get_base_url

    assert get_base_url() == DEFAULT_BASE_URL
    monkeypatch.setenv("VULTR_INFERENCE_BASE_URL", "https://example.test/v1/")
    assert get_base_url() == "https://example.test/v1"


def _fake_message(*, content=None, tool_calls=None):
    return SimpleNamespace(content=content, tool_calls=tool_calls or [])


def _fake_response(message):
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_run_agent_query_text_only(monkeypatch: pytest.MonkeyPatch):
    import agent as agent_mod
    import llm_client

    calls = []

    def fake_chat(messages, **kwargs):
        calls.append({"messages": list(messages), "kwargs": kwargs})
        return _fake_response(_fake_message(content="Swim volume looks solid."))

    monkeypatch.setenv("VULTR_INFERENCE_API_KEY", "test-key-not-real")
    llm_client.reset_client()
    monkeypatch.setattr(agent_mod, "chat_completion", fake_chat)
    monkeypatch.setattr(
        agent_mod, "build_athlete_prompt_context", lambda: "ATHLETE PROFILE: Test"
    )

    out = agent_mod.run_agent_query("How is my swim volume?", session_id="t1")
    assert out == "Swim volume looks solid."
    assert calls and calls[0]["kwargs"]["tools"]
    assert calls[0]["messages"][0]["role"] == "system"
    assert "Privacy" in calls[0]["messages"][0]["content"]


def test_run_agent_query_tool_loop(monkeypatch: pytest.MonkeyPatch):
    import agent as agent_mod

    tool_call = SimpleNamespace(
        id="call_1",
        function=SimpleNamespace(
            name="execute_sql_query",
            arguments=json.dumps({"query": "SELECT COUNT(*) FROM activities"}),
        ),
    )
    responses = [
        _fake_response(_fake_message(content="", tool_calls=[tool_call])),
        _fake_response(_fake_message(content="You have 12 activities.")),
    ]

    def fake_chat(messages, **kwargs):
        return responses.pop(0)

    monkeypatch.setattr(agent_mod, "chat_completion", fake_chat)
    monkeypatch.setattr(
        agent_mod,
        "execute_sql_query",
        lambda q: "Columns: ['COUNT(*)']\nRows: [(12,)]",
    )
    monkeypatch.setattr(
        agent_mod, "build_athlete_prompt_context", lambda: "ATHLETE PROFILE: Test"
    )

    out = agent_mod.run_agent_query("How many activities?", session_id="tool_sess")
    assert out == "You have 12 activities."
    history = agent_mod._SESSION_MESSAGES["tool_sess"]
    assert any(m.get("role") == "tool" for m in history)


def test_unknown_tool_refused(monkeypatch: pytest.MonkeyPatch):
    import agent as agent_mod

    assert "unknown tool" in agent_mod._dispatch_tool_call("drop_table", "{}").lower()


def test_agent_tool_map_is_controlled():
    import agent as agent_mod

    assert set(agent_mod.AGENT_TOOL_MAP.keys()) == {"execute_sql_query"}
    assert "execute_sql_query" in agent_mod.AGENT_TOOLS[0]["function"]["name"]


def test_failed_turn_does_not_poison_session(monkeypatch: pytest.MonkeyPatch):
    import agent as agent_mod

    session = "poison_check"
    agent_mod._SESSION_MESSAGES[session] = [
        {"role": "system", "content": "sys"},
    ]
    before = list(agent_mod._SESSION_MESSAGES[session])

    def boom(*_a, **_k):
        raise RuntimeError("provider down")

    monkeypatch.setattr(agent_mod, "chat_completion", boom)
    out = agent_mod.run_agent_query("hi", session_id=session)
    assert out.startswith("Error executing query:")
    assert agent_mod._SESSION_MESSAGES[session] == before


def test_tool_cap_does_not_poison_session(monkeypatch: pytest.MonkeyPatch):
    import agent as agent_mod

    session = "cap_check"
    agent_mod._SESSION_MESSAGES[session] = [
        {"role": "system", "content": "sys"},
    ]
    before = list(agent_mod._SESSION_MESSAGES[session])
    tool_call = SimpleNamespace(
        id="call_cap",
        function=SimpleNamespace(
            name="execute_sql_query",
            arguments=json.dumps({"query": "SELECT 1"}),
        ),
    )

    monkeypatch.setattr(agent_mod, "MAX_TOOL_ROUNDS", 1)
    monkeypatch.setattr(
        agent_mod,
        "chat_completion",
        lambda *a, **k: _fake_response(_fake_message(content="", tool_calls=[tool_call])),
    )
    monkeypatch.setattr(agent_mod, "execute_sql_query", lambda q: "ok")

    out = agent_mod.run_agent_query("loop?", session_id=session)
    assert "tool call limit" in out.lower()
    assert agent_mod._SESSION_MESSAGES[session] == before


def test_ai_query_execute_query_uses_guarded_path(monkeypatch: pytest.MonkeyPatch):
    import ai_query

    called = {}

    def fake_guarded(sql: str) -> str:
        called["sql"] = sql
        return "Rejected: only read-only SELECT queries are permitted."

    monkeypatch.setattr(ai_query, "execute_sql_query", fake_guarded)
    out = ai_query.execute_query("DELETE FROM activities")
    assert called["sql"] == "DELETE FROM activities"
    assert "Rejected" in out
