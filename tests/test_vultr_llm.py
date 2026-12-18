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


def test_per_message_tool_call_budget_refuses_excess(
    monkeypatch: pytest.MonkeyPatch,
):
    """Extra tool_calls in one assistant message get a clear tool refusal."""
    import agent as agent_mod

    session = "budget_msg"
    agent_mod._SESSION_MESSAGES[session] = [{"role": "system", "content": "sys"}]
    before = list(agent_mod._SESSION_MESSAGES[session])

    many = [
        SimpleNamespace(
            id=f"c{i}",
            function=SimpleNamespace(
                name="execute_sql_query",
                arguments=json.dumps({"query": f"SELECT {i}"}),
            ),
        )
        for i in range(5)
    ]
    dispatched = []

    responses = [
        _fake_response(_fake_message(content="", tool_calls=many)),
        _fake_response(_fake_message(content="Done with budget.")),
    ]

    def fake_chat(*_a, **_k):
        return responses.pop(0)

    monkeypatch.setattr(agent_mod, "MAX_TOOL_CALLS_PER_MESSAGE", 3)
    monkeypatch.setattr(agent_mod, "MAX_TOOL_CALLS_PER_TURN", 8)
    monkeypatch.setattr(agent_mod, "chat_completion", fake_chat)

    def tracking_sql(q: str) -> str:
        dispatched.append(q)
        return "Columns: ['x']\nRows: [(1,)]"

    monkeypatch.setattr(agent_mod, "execute_sql_query", tracking_sql)

    out = agent_mod.run_agent_query("many tools?", session_id=session)
    assert out == "Done with budget."
    assert len(dispatched) == 3
    # Session committed only after final answer; ensure budget refusals were used.
    history = agent_mod._SESSION_MESSAGES[session]
    tool_msgs = [m for m in history if m.get("role") == "tool"]
    assert len(tool_msgs) == 5
    assert sum(1 for m in tool_msgs if "budget exceeded" in m["content"]) == 2
    assert before[0] in history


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


def test_ai_query_schema_documents_optional_user_id():
    import ai_query

    assert "user_id" in ai_query.DB_SCHEMA
    assert "OPTIONAL" in ai_query.DB_SCHEMA.upper() or "optional" in ai_query.DB_SCHEMA


def test_sql_allows_activities_without_user_id_column(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    """Classic DATABASE.md schema (no user_id) must still answer SELECT."""
    import agent as agent_mod
    import sqlite3

    db = tmp_path / "no_uid.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE activities ("
        "id INTEGER PRIMARY KEY, sport_type TEXT, distance_meters REAL)"
    )
    conn.execute(
        "INSERT INTO activities (id, sport_type, distance_meters) VALUES (1, 'Swim', 2000)"
    )
    conn.commit()
    conn.close()

    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db))
    monkeypatch.delenv("AEROSYNC_OWNER_USER_ID", raising=False)

    out = agent_mod.execute_sql_query(
        "SELECT COUNT(*) AS n, SUM(distance_meters) AS d FROM activities"
    )
    assert out.startswith("Columns:")
    assert "(1," in out or "1," in out
    assert "Refused" not in out


def test_sql_scopes_when_user_id_present(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    import agent as agent_mod
    import sqlite3

    db = tmp_path / "with_uid.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE activities ("
        "id INTEGER PRIMARY KEY, user_id INTEGER, distance_meters REAL)"
    )
    conn.executemany(
        "INSERT INTO activities (id, user_id, distance_meters) VALUES (?, ?, ?)",
        [(1, 10, 1000.0), (2, 10, 500.0), (3, 99, 9999.0)],
    )
    conn.commit()
    conn.close()

    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db))
    monkeypatch.setenv("AEROSYNC_OWNER_USER_ID", "10")

    out = agent_mod.execute_sql_query("SELECT COUNT(*) FROM activities")
    assert "Refused" not in out
    assert "(2," in out or "(2,)" in out


def test_sql_refuses_ambiguous_multi_owner(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    import agent as agent_mod
    import sqlite3

    db = tmp_path / "multi.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE activities ("
        "id INTEGER PRIMARY KEY, user_id INTEGER, distance_meters REAL)"
    )
    conn.execute(
        "CREATE TABLE activity_metrics ("
        "activity_id INTEGER PRIMARY KEY, training_stress_score REAL)"
    )
    conn.executemany(
        "INSERT INTO activities (id, user_id, distance_meters) VALUES (?, ?, ?)",
        [(1, 10, 1000.0), (2, 20, 500.0)],
    )
    conn.executemany(
        "INSERT INTO activity_metrics (activity_id, training_stress_score) "
        "VALUES (?, ?)",
        [(1, 50.0), (2, 60.0)],
    )
    conn.commit()
    conn.close()

    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db))
    monkeypatch.delenv("AEROSYNC_OWNER_USER_ID", raising=False)

    out = agent_mod.execute_sql_query("SELECT COUNT(*) FROM activities")
    assert out.startswith("Refused:")

    # Related tables must also be refused when ownership is ambiguous
    # (not only statements that mention the activities token).
    metrics = agent_mod.execute_sql_query(
        "WITH x AS (SELECT training_stress_score FROM activity_metrics) "
        "SELECT SUM(training_stress_score) FROM x"
    )
    assert metrics.startswith("Refused:")
    assert "110" not in metrics


def test_ask_aerosync_skips_answer_model_on_refusal(
    monkeypatch: pytest.MonkeyPatch,
):
    import ai_query

    calls = []

    monkeypatch.setattr(ai_query, "generate_sql", lambda q: "SELECT 1 FROM activities")
    monkeypatch.setattr(
        ai_query,
        "execute_query",
        lambda sql: "Refused: the owning athlete could not be determined",
    )

    def boom(prompt: str) -> str:
        calls.append(prompt)
        raise AssertionError("answer model must not run on refusals")

    monkeypatch.setattr(ai_query, "_completion_text", boom)
    out = ai_query.ask_aerosync("how far?")
    assert out.startswith("Refused:")
    assert calls == []


def _seed_multi_owner_db(tmp_path, *, with_related: bool = False):
    import sqlite3

    db = tmp_path / "bypass.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE activities ("
        "id INTEGER PRIMARY KEY, user_id INTEGER, distance_meters REAL)"
    )
    conn.executemany(
        "INSERT INTO activities (id, user_id, distance_meters) VALUES (?, ?, ?)",
        [(1, 10, 100.0), (2, 99, 9999.0)],
    )
    if with_related:
        conn.execute(
            "CREATE TABLE activity_streams ("
            "activity_id INTEGER, time_seconds INTEGER, watts REAL)"
        )
        conn.execute(
            "CREATE TABLE activity_metrics ("
            "activity_id INTEGER PRIMARY KEY, training_stress_score REAL)"
        )
        conn.executemany(
            "INSERT INTO activity_streams (activity_id, time_seconds, watts) "
            "VALUES (?, ?, ?)",
            [(1, 0, 200.0), (1, 1, 210.0), (2, 0, 900.0)],
        )
        conn.execute(
            "INSERT INTO activity_metrics (activity_id, training_stress_score) "
            "VALUES (1, 50.0), (2, 999.0)"
        )
    conn.commit()
    conn.close()
    return db


def test_owner_scope_hides_other_athletes_structurally(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    """Filtered memory clone: any activities accessor sees only the owner."""
    import agent as agent_mod

    db = _seed_multi_owner_db(tmp_path)
    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db))
    monkeypatch.setenv("AEROSYNC_OWNER_USER_ID", "10")

    # Bypass spellings that defeated TEMP VIEW + narrow denylist.
    cases = [
        "SELECT COUNT(*), SUM(distance_meters) FROM activities",
        "SELECT COUNT(*), SUM(distance_meters) FROM main.activities",
        "SELECT COUNT(*), SUM(distance_meters) FROM main.[activities]",
        "SELECT COUNT(*), SUM(distance_meters) FROM [main].[activities]",
        "SELECT COUNT(*), SUM(distance_meters) FROM main./*x*/activities",
        "SELECT COUNT(*), SUM(distance_meters) FROM main--comment\n.activities",
        'SELECT COUNT(*), SUM(distance_meters) FROM "main"."activities"',
        "WITH x AS (SELECT distance_meters FROM main.[activities]) "
        "SELECT COUNT(*), SUM(distance_meters) FROM x",
    ]
    for sql in cases:
        out = agent_mod.execute_sql_query(sql)
        assert out.startswith("Columns:"), (sql, out)
        assert "9999" not in out, (sql, out)
        # One owner row, sum distance 100.0
        assert "(1," in out or "(1, 100" in out, (sql, out)


def test_owner_clone_attach_uses_uri_mode(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    """Memory connection must enable URI so file:?mode=ro ATTACH works."""
    import agent as agent_mod

    db = _seed_multi_owner_db(tmp_path)
    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db.resolve()))
    monkeypatch.setenv("AEROSYNC_OWNER_USER_ID", "10")

    conn, owner, mode = agent_mod.open_scoped_connection(str(db.resolve()))
    try:
        assert mode == agent_mod.SCOPE_OWNER
        assert owner == 10
        n = conn.execute("SELECT COUNT(*) FROM activities").fetchone()[0]
        assert n == 1
    finally:
        conn.close()


def test_owner_clone_includes_metrics_not_streams(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    import agent as agent_mod

    db = _seed_multi_owner_db(tmp_path, with_related=True)
    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db))
    monkeypatch.setenv("AEROSYNC_OWNER_USER_ID", "10")

    # Raw streams must not be eagerly cloned or queryable by default.
    streams = agent_mod.execute_sql_query(
        "SELECT COUNT(*), SUM(watts) FROM activity_streams"
    )
    assert streams.startswith("Rejected:")
    assert "privacy" in streams.lower() or "not available" in streams.lower()

    conn, _, mode = agent_mod.open_scoped_connection(str(db))
    try:
        assert mode == agent_mod.SCOPE_OWNER
        names = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        assert "activities" in names
        assert "activity_metrics" in names
        assert "activity_streams" not in names
    finally:
        conn.close()

    metrics = agent_mod.execute_sql_query(
        "SELECT training_stress_score FROM activity_metrics"
    )
    assert metrics.startswith("Columns:")
    assert "999" not in metrics
    assert "50" in metrics


def test_validate_blocks_activity_streams():
    import agent as agent_mod

    err = agent_mod.validate_read_only_query(
        "SELECT watts FROM activity_streams WHERE activity_id = 1"
    )
    assert err is not None
    assert "activity_streams" in err
