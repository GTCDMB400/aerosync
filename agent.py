"""
AeroSync AI — Core Agent Execution Engine with Athlete Profile Support

Phase 0 security boundary
-------------------------
The SQL tool handed to the model is strictly read-only and athlete-scoped:

  * one SQL statement per call — statement chaining is rejected
  * the statement must begin with SELECT or WITH
  * destructive / DDL / transaction keywords are rejected before execution
  * credential tables and other users' profile tables are rejected
  * the connection is opened in SQLite read-only mode (``mode=ro``), so even a
    bypass of the checks above cannot mutate the database file
  * ``activities`` is shadowed by a temporary view filtered to the owning
    athlete, so model-authored SQL cannot aggregate across users
  * result sets are capped at ``AEROSYNC_MAX_RESULT_ROWS`` rows (default 200)

Owner resolution (single-athlete MVP)
-------------------------------------
``AEROSYNC_OWNER_USER_ID`` when set; otherwise inferred from the database when
``activities`` contains exactly one distinct ``user_id``. If the owner cannot
be determined, activity queries are refused rather than run unscoped.
"""

import os
import re
import sys
import sqlite3
import warnings
from pathlib import Path
from google import genai
from google.genai import types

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

_CLIENT = None
_SESSION_CHATS = {}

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
    env_path = os.getenv("AEROSYNC_DB_PATH")
    if env_path:
        return env_path
    local = os.path.join(os.path.dirname(__file__), "aerosync.db")
    return local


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
    return None


def resolve_owner_user_id(conn):
    """Determine which athlete owns the activity rows.

    Returns the configured owner, or the single distinct owner present in
    `activities`. Returns None when ownership is ambiguous — callers must
    refuse to run activity queries in that case.
    """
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


def open_scoped_connection(db_path):
    """Open `db_path` read-only and shadow `activities` with an owner-scoped view."""
    conn = sqlite3.connect("file:" + db_path + "?mode=ro", uri=True)
    owner = resolve_owner_user_id(conn)
    if owner is not None:
        # `owner` is an int, so it cannot carry SQL injection. SQLite does not
        # permit bound parameters inside a view definition.
        conn.execute(
            "CREATE TEMP VIEW activities AS "
            "SELECT * FROM main.activities WHERE user_id = " + str(int(owner))
        )
    return conn, owner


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
        conn, owner = open_scoped_connection(db_path)
    except sqlite3.Error as exc:
        return "Database error: " + str(exc)

    try:
        if owner is None and re.search(r"\bactivities\b", query, re.IGNORECASE):
            return ("Refused: the owning athlete could not be determined, so activity "
                    "data cannot be queried safely. Set AEROSYNC_OWNER_USER_ID.")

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


BASE_SYSTEM_INSTRUCTION = """
You are AeroSync AI, an expert endurance coaching and athletic intelligence agent.
When answering athletic queries (power, heart rate, volume, distance, pace):
1. Query the database using SQL tools when precise biometric or activity numbers are required.
2. For power queries (e.g. "highest power activity" or "peak power"), check cycling activities and peak/max power values from the database, then report the computed peak cycling power.
3. Utilize the athlete's biometrics (FTP, weight, height) to calculate relative performance metrics like W/kg when analyzing cycling data.
4. If the user asks for metrics or information not available in the database or unsupported by the platform (e.g., direct VO2max lab measurements, bike frame colors), clearly state that the data is not available or unsupported.
5. Be concise, precise, and supportive.
6. The SQL tool is read-only and scoped to this athlete. It accepts a single SELECT statement only. Write operations, DDL, multiple statements, credential tables, and other users' records are rejected. If a query is rejected, rewrite it as a single SELECT over the activities table rather than retrying the same statement.
"""


def get_full_system_instruction() -> str:
    athlete_context = build_athlete_prompt_context()
    return f"{BASE_SYSTEM_INSTRUCTION}\n\n{athlete_context}"


def _get_client():
    global _CLIENT
    if _CLIENT is None:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        _CLIENT = genai.Client(api_key=api_key)
    return _CLIENT


def _extract_text_safely(response) -> str:
    """Extracts text directly from candidates to avoid SDK warnings on function calls."""
    text_parts = []
    if hasattr(response, "candidates") and response.candidates:
        for cand in response.candidates:
            if hasattr(cand, "content") and cand.content and hasattr(cand.content, "parts"):
                for part in cand.content.parts:
                    if hasattr(part, "text") and part.text:
                        text_parts.append(part.text)

    if text_parts:
        return "".join(text_parts)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if hasattr(response, "text") and response.text:
                return response.text
    except Exception:
        pass

    return "Query executed successfully."


def run_agent_query(query: str, session_id: str = "default_session", **kwargs) -> str:
    """Executes an agent query using Gemini with tool support and session memory."""
    client = _get_client()

    config = types.GenerateContentConfig(
        system_instruction=get_full_system_instruction(),
        tools=[execute_sql_query],
    )

    if session_id not in _SESSION_CHATS:
        _SESSION_CHATS[session_id] = client.chats.create(
            model="gemini-flash-latest",
            config=config
        )

    chat = _SESSION_CHATS[session_id]

    try:
        response = chat.send_message(query)
        return _extract_text_safely(response)
    except Exception as e:
        return f"Error executing query: {str(e)}"


def _save_message(session_id: str, role: str, content: str):
    """Helper for manual message logging into session history."""
    pass
