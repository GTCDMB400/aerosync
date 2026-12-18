"""
AeroSync AI — Core Agent Execution Engine with Athlete Profile Support

Phase 0 security boundary
-------------------------
The SQL tool handed to the model is strictly read-only and athlete-scoped:

  * one SQL statement per call — statement chaining is rejected
  * the statement must begin with SELECT or WITH
  * destructive / DDL / transaction keywords are rejected before execution
  * credential tables and other users' profile tables are rejected
  * the on-disk database is opened read-only (``mode=ro`` / URI attach), so the
    tool cannot mutate the athlete file
  * when owner scoping applies, activity rows are copied into an ephemeral
    in-memory database that contains **only** that athlete's ``activities``
    (plus lightweight ``activity_metrics`` when present); the source DB is
    then detached. Raw ``activity_streams`` are never copied. Schema-qualified
    names cannot reach other athletes' rows because those rows are not present
  * SQL naming ``activity_streams`` is refused by default (privacy / size)
  * result sets are capped at ``AEROSYNC_MAX_RESULT_ROWS`` rows (default 200)

Owner resolution (single-athlete MVP)
-------------------------------------
* If ``activities`` has no ``user_id`` column (documented local schema), the
  whole table is treated as the single athlete — queries run read-only on the
  file (no cross-athlete rows to leak).
* If ``user_id`` exists: ``AEROSYNC_OWNER_USER_ID`` when set; otherwise inferred
  when exactly one distinct non-NULL ``user_id`` is present. Ambiguous ownership
  refuses **all** SQL-tool queries (not only those naming ``activities``) rather
  than running unscoped against related tables.
"""

import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any
from urllib.parse import quote

from llm_client import chat_completion, get_llm_model

# Load .env before any module that reads AEROSYNC_* at import/call time.
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        load_dotenv()
except ImportError:
    pass

# Import profile manager (after dotenv so AEROSYNC_DB_PATH from .env is visible)
try:
    from profile_manager import build_athlete_prompt_context, get_athlete_profile
except ImportError:
    def build_athlete_prompt_context():
        return "ATHLETE PROFILE: Default Athlete (Cycling, Swimming)"

#: Per-session OpenAI-style message lists (system + turns).
_SESSION_MESSAGES: dict[str, list[dict[str, Any]]] = {}

#: Cap outer chat↔tool rounds so a misbehaving model cannot loop forever.
MAX_TOOL_ROUNDS = 8
#: Cap real execute_sql_query dispatches from a single assistant message.
MAX_TOOL_CALLS_PER_MESSAGE = 3
#: Cap total real tool dispatches across one run_agent_query turn.
MAX_TOOL_CALLS_PER_TURN = 8

_TOOL_BUDGET_REFUSAL = (
    "Rejected: tool-call budget exceeded for this turn "
    "(per-message or cumulative cap). Narrow the question."
)

#: OpenAI-compatible tool schema for the guarded SQL reader.
EXECUTE_SQL_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "execute_sql_query",
        "description": (
            "Run a single read-only SELECT against this athlete's activity data. "
            "Use for precise biometric or volume numbers. Rejected if not a single "
            "SELECT/WITH, or if it touches credential/profile tables."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "A single SQLite SELECT (or WITH … SELECT) statement.",
                }
            },
            "required": ["query"],
        },
    },
}

AGENT_TOOLS = [EXECUTE_SQL_TOOL]

# ---------------------------------------------------------------------------
# Phase 0 security boundary
# ---------------------------------------------------------------------------

DEFAULT_MAX_RESULT_ROWS = 200

#: Keywords that must never appear in a query executed by the AI tool.
FORBIDDEN_KEYWORDS = (
    "insert", "update", "delete", "drop", "alter", "attach", "detach",
    "pragma", "create", "replace", "vacuum", "reindex", "truncate",
    "grant", "revoke", "begin", "commit", "rollback", "savepoint",
    "release", "analyze", "load_extension",
)

#: Tables the AI tool must never read: credentials, sessions, other users'
#: profiles, and conversation history. Athlete activity data is reachable only
#: through the owner-scoped `activities` view.
FORBIDDEN_TABLES = (
    "users", "user_sessions",
    "strava_tokens", "strava_auth",
    "athlete_profiles", "profiles", "user_profiles",
    "conversations", "conversation_messages",
    "sqlite_master", "sqlite_sequence",
)


def max_result_rows() -> int:
    """Maximum number of rows returned to the model."""
    try:
        return max(1, int(os.getenv("AEROSYNC_MAX_RESULT_ROWS", str(DEFAULT_MAX_RESULT_ROWS))))
    except (TypeError, ValueError):
        return DEFAULT_MAX_RESULT_ROWS


def resolve_db_path() -> str:
    """Resolve which database to read, honouring AEROSYNC_DB_PATH."""
    env_path = (os.getenv("AEROSYNC_DB_PATH") or "").strip()
    if env_path:
        return env_path
    return os.path.join(os.path.dirname(__file__), "aerosync.db")


def validate_read_only_query(query: str) -> str | None:
    """Return an error message if `query` is not a single read-only SELECT.

    Returns None when the query is acceptable.
    """
    if not isinstance(query, str) or not query.strip():
        return "Rejected: empty query."

    stripped = query.strip()
    while stripped.endswith(";"):
        stripped = stripped[:-1].rstrip()
    if not stripped:
        return "Rejected: empty query."
    if ";" in stripped:
        return "Rejected: multiple SQL statements are not permitted."

    lowered = stripped.lower()
    if not (lowered.startswith("select") or lowered.startswith("with")):
        return "Rejected: only read-only SELECT queries are permitted."

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(r"\b" + re.escape(keyword) + r"\b", lowered):
            return ("Rejected: '" + keyword.upper() + "' is not permitted — "
                    "this tool is read-only.")

    for table in FORBIDDEN_TABLES:
        if re.search(r"\b" + re.escape(table) + r"\b", lowered):
            return ("Rejected: access to '" + table + "' is not permitted by the "
                    "AeroSync read-only query boundary.")

    for table in RAW_STREAM_TABLES:
        if re.search(r"\b" + re.escape(table) + r"\b", lowered):
            return (
                "Rejected: raw '" + table + "' samples are not available to the "
                "SQL tool by default (privacy and size). Ask using activity-level "
                "summaries or metrics instead."
            )
    return None


#: Scope modes for activity queries (single-athlete MVP).
SCOPE_SINGLE_ATHLETE = "single_athlete_unscoped"
SCOPE_OWNER = "owner_scoped"
SCOPE_AMBIGUOUS = "ambiguous"


def activities_has_user_id(conn) -> bool:
    """True when main.activities declares a user_id column."""
    try:
        # Prefer schema-qualified pragma form; fall back for older SQLite.
        try:
            rows = conn.execute("PRAGMA main.table_info(activities)").fetchall()
        except sqlite3.Error:
            rows = conn.execute("PRAGMA table_info(activities)").fetchall()
    except sqlite3.Error:
        return False
    return any(str(row[1]).lower() == "user_id" for row in rows)


def resolve_owner_user_id(conn):
    """Return owner id when activities can be scoped by user_id; else None.

    Prefer ``AEROSYNC_OWNER_USER_ID``. Otherwise use the sole distinct non-NULL
    ``user_id``. Returns None when the column is missing or ownership is not
    uniquely determined — see ``resolve_activity_scope``.
    """
    if not activities_has_user_id(conn):
        return None
    configured = os.getenv("AEROSYNC_OWNER_USER_ID")
    if configured is not None and configured.strip():
        try:
            return int(configured.strip())
        except ValueError:
            return None
    try:
        rows = conn.execute(
            "SELECT DISTINCT user_id FROM main.activities WHERE user_id IS NOT NULL"
        ).fetchall()
    except sqlite3.Error:
        return None
    if len(rows) == 1:
        return int(rows[0][0])
    return None


def resolve_activity_scope(conn) -> tuple[int | None, str]:
    """Decide how activity rows may be queried.

    Returns ``(owner_id_or_None, mode)`` where mode is one of:
    ``SCOPE_SINGLE_ATHLETE`` (no user_id / all NULL — whole table is in scope),
    ``SCOPE_OWNER`` (filter to owner_id), or ``SCOPE_AMBIGUOUS`` (refuse).
    """
    if not activities_has_user_id(conn):
        return None, SCOPE_SINGLE_ATHLETE

    configured = os.getenv("AEROSYNC_OWNER_USER_ID")
    if configured is not None and configured.strip():
        try:
            return int(configured.strip()), SCOPE_OWNER
        except ValueError:
            return None, SCOPE_AMBIGUOUS

    try:
        rows = conn.execute(
            "SELECT DISTINCT user_id FROM main.activities WHERE user_id IS NOT NULL"
        ).fetchall()
    except sqlite3.Error:
        return None, SCOPE_AMBIGUOUS

    if len(rows) == 1:
        return int(rows[0][0]), SCOPE_OWNER
    if len(rows) == 0:
        # Column exists but every row is NULL — single-athlete fixture shape.
        return None, SCOPE_SINGLE_ATHLETE
    return None, SCOPE_AMBIGUOUS


#: Lightweight child tables keyed by ``activity_id`` cloned with the owner when present.
#: Raw ``activity_streams`` are intentionally omitted (privacy + cost): second-by-second
#: samples are not copied into the owner clone and SQL that names them is refused.
OWNER_RELATED_TABLES = (
    "activity_metrics",
)

#: Tables holding raw second-by-second / GPS-adjacent samples — blocked by default.
RAW_STREAM_TABLES = (
    "activity_streams",
)


def _readonly_file_uri(db_path: str) -> str:
    """Build a ``file:`` URI with ``mode=ro`` for ATTACH / connect (uri=True)."""
    abs_path = str(Path(db_path).resolve())
    return "file:" + quote(abs_path, safe="/") + "?mode=ro"


def _probe_activity_scope(db_path: str) -> tuple[int | None, str]:
    """Read ownership metadata from a short-lived read-only connection."""
    probe = sqlite3.connect(_readonly_file_uri(db_path), uri=True)
    try:
        return resolve_activity_scope(probe)
    finally:
        probe.close()


def _attached_table_exists(conn, schema: str, table: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM "
        + schema
        + ".sqlite_master WHERE type IN ('table', 'view') AND name = ? LIMIT 1",
        (table,),
    ).fetchone()
    return row is not None


def _owner_scoped_memory_connection(db_path: str, owner: int):
    """Build an in-memory DB containing only ``owner``'s activity data.

    Opens a URI-enabled in-memory connection, ATTACHes the on-disk DB read-only,
    copies filtered ``activities`` plus lightweight related tables (e.g.
    ``activity_metrics``) keyed by those activity ids, then DETACHes the source.
    Raw ``activity_streams`` are never copied. Other athletes' rows never exist
    on the query connection.
    """
    # uri=True is required so ATTACH of a file:…?mode=ro URI is parsed as a URI
    # on default Python/SQLite builds (plain ":memory:" ignores URI filenames).
    mem = sqlite3.connect("file:aerosync_owner_scope?mode=memory", uri=True)
    owner_id = int(owner)
    src = "_aerosync_src"
    mem.execute("ATTACH DATABASE ? AS " + src, (_readonly_file_uri(db_path),))
    try:
        mem.execute(
            "CREATE TABLE activities AS "
            "SELECT * FROM "
            + src
            + ".activities WHERE user_id = "
            + str(owner_id)
        )
        for table in OWNER_RELATED_TABLES:
            if not _attached_table_exists(mem, src, table):
                continue
            # Restrict to activity ids already in the owner-only activities table.
            mem.execute(
                "CREATE TABLE "
                + table
                + " AS SELECT t.* FROM "
                + src
                + "."
                + table
                + " AS t "
                "INNER JOIN activities AS a ON a.id = t.activity_id"
            )
    finally:
        mem.execute("DETACH DATABASE " + src)
    mem.execute("PRAGMA query_only = ON")
    return mem


def open_scoped_connection(db_path):
    """Open a connection safe for model-authored SELECTs.

    * ``SCOPE_OWNER`` — in-memory filtered clone (base file detached).
    * otherwise — read-only URI open of ``db_path``.

    Returns ``(conn, owner_id_or_None, scope_mode)``.
    """
    owner, mode = _probe_activity_scope(db_path)
    if mode == SCOPE_OWNER and owner is not None:
        return _owner_scoped_memory_connection(db_path, owner), owner, mode

    conn = sqlite3.connect(_readonly_file_uri(db_path), uri=True)
    return conn, owner, mode


def execute_sql_query(query: str) -> str:
    """Execute a read-only, athlete-scoped SELECT against the AeroSync database.

    See the module docstring for the enforced boundary. A refusal or error is
    returned as a string so the model can adapt, rather than raised.
    """
    error = validate_read_only_query(query)
    if error:
        return error

    db_path = resolve_db_path()
    if not os.path.exists(db_path):
        return "Database error: database file not found at " + db_path

    try:
        conn, owner, mode = open_scoped_connection(db_path)
    except sqlite3.Error as exc:
        return "Database error: " + str(exc)

    try:
        if mode == SCOPE_AMBIGUOUS:
            # Refuse every statement — related tables (e.g. activity_metrics) must
            # not run unscoped on the full on-disk DB when ownership is unclear.
            return (
                "Refused: the owning athlete could not be determined, so the SQL "
                "tool cannot run safely. Set AEROSYNC_OWNER_USER_ID, or use a "
                "single-athlete database (one user_id, or no user_id column)."
            )

        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchmany(max_result_rows())
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        truncated = cursor.fetchone() is not None
        result = "Columns: " + str(columns) + "\nRows: " + str(rows)
        if truncated:
            result += "\n(truncated to the first " + str(max_result_rows()) + " rows)"
        return result
    except Exception as exc:
        return "Database error: " + str(exc)
    finally:
        conn.close()


#: Controlled tool registry — only these names are callable by the model.
AGENT_TOOL_MAP = {
    "execute_sql_query": lambda **kwargs: execute_sql_query(
        str(kwargs.get("query", "") or "")
    ),
}


BASE_SYSTEM_INSTRUCTION = """
You are AeroSync AI, an expert endurance coaching and athletic intelligence agent.
When answering athletic queries (power, heart rate, volume, distance, pace):
1. Query the database using SQL tools when precise biometric or activity numbers are required.
2. For power queries (e.g. "highest power activity" or "peak power"), check cycling activities and peak/max power values from the database, then report the computed peak cycling power.
3. Utilize the athlete's biometrics (FTP, weight, height) to calculate relative performance metrics like W/kg when analyzing cycling data.
4. If the user asks for metrics or information not available in the database or unsupported by the platform (e.g., direct VO2max lab measurements, bike frame colors), clearly state that the data is not available or unsupported.
5. Be concise, precise, and supportive.
6. The SQL tool is read-only and scoped to this athlete. It accepts a single SELECT statement only. Write operations, DDL, multiple statements, credential tables, and other users' records are rejected. If a query is rejected, rewrite it as a single SELECT over the activities table rather than retrying the same statement.

Privacy (mandatory):
- Reason only over query-relevant summaries and aggregate metrics.
- Never request or echo credentials, API keys, tokens, passwords, or auth material.
- Do not include direct provider/athlete identifiers, GPS/route polylines, or raw stream samples in tool args or answers unless the athlete explicitly authorized that feature.
- Prefer sport totals, averages, and peaks over raw row dumps.
"""


def get_full_system_instruction() -> str:
    athlete_context = build_athlete_prompt_context()
    return f"{BASE_SYSTEM_INSTRUCTION}\n\n{athlete_context}"


def _message_content_text(message) -> str:
    content = getattr(message, "content", None)
    if isinstance(content, str) and content.strip():
        return content
    return ""


def _dispatch_tool_call(name: str, arguments_json: str) -> str:
    """Run a named tool from AGENT_TOOL_MAP; unknown names are refused."""
    fn = AGENT_TOOL_MAP.get(name)
    if fn is None:
        return f"Rejected: unknown tool '{name}'. Only execute_sql_query is available."
    try:
        args = json.loads(arguments_json) if arguments_json else {}
        if not isinstance(args, dict):
            return "Rejected: tool arguments must be a JSON object."
        return str(fn(**args))
    except json.JSONDecodeError:
        return "Rejected: tool arguments were not valid JSON."
    except TypeError as exc:
        return f"Rejected: invalid tool arguments ({exc})."
    except Exception as exc:
        return f"Tool error: {exc}"


def _assistant_message_dict(message) -> dict[str, Any]:
    """Serialize an OpenAI assistant message (including tool_calls) for history."""
    entry: dict[str, Any] = {
        "role": "assistant",
        "content": message.content if message.content is not None else "",
    }
    tool_calls = getattr(message, "tool_calls", None) or []
    if tool_calls:
        serialized = []
        for tc in tool_calls:
            serialized.append(
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments or "{}",
                    },
                }
            )
        entry["tool_calls"] = serialized
    return entry


def clear_session(session_id: str) -> None:
    """Drop in-memory session history (tests / explicit reset)."""
    _SESSION_MESSAGES.pop(session_id, None)


def run_agent_query(query: str, session_id: str = "default_session", **kwargs) -> str:
    """Execute an agent query via Vultr chat completions with tool support.

    Session history is only updated after a successful final assistant answer.
    Provider failures and tool-round caps leave the prior session untouched so
    a bad turn cannot poison later chat/digest calls in the same process.
    """
    if session_id not in _SESSION_MESSAGES:
        _SESSION_MESSAGES[session_id] = [
            {"role": "system", "content": get_full_system_instruction()},
        ]

    # Copy so failed / capped turns do not mutate the shared session list.
    messages: list[dict[str, Any]] = [
        dict(m) for m in _SESSION_MESSAGES[session_id]
    ]
    messages.append({"role": "user", "content": query})

    try:
        tool_dispatches = 0
        for _ in range(MAX_TOOL_ROUNDS):
            response = chat_completion(
                messages,
                tools=AGENT_TOOLS,
                tool_choice="auto",
                model=kwargs.get("model") or get_llm_model(),
            )
            choice = response.choices[0]
            message = choice.message
            tool_calls = list(getattr(message, "tool_calls", None) or [])
            messages.append(_assistant_message_dict(message))

            if not tool_calls:
                text = _message_content_text(message)
                _SESSION_MESSAGES[session_id] = messages
                return text if text else "Query executed successfully."

            for index, tc in enumerate(tool_calls):
                if (
                    index >= MAX_TOOL_CALLS_PER_MESSAGE
                    or tool_dispatches >= MAX_TOOL_CALLS_PER_TURN
                ):
                    result = _TOOL_BUDGET_REFUSAL
                else:
                    tool_dispatches += 1
                    result = _dispatch_tool_call(
                        tc.function.name,
                        tc.function.arguments or "{}",
                    )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    }
                )

        return (
            "Error executing query: tool call limit reached without a final answer. "
            "Try a narrower question."
        )
    except Exception as e:
        return f"Error executing query: {str(e)}"


def _save_message(session_id: str, role: str, content: str):
    """Helper for manual message logging into session history."""
    if session_id not in _SESSION_MESSAGES:
        _SESSION_MESSAGES[session_id] = [
            {"role": "system", "content": get_full_system_instruction()},
        ]
    mapped = "assistant" if role in ("model", "assistant") else role
    _SESSION_MESSAGES[session_id].append({"role": mapped, "content": content})
