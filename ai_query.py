"""Legacy NL→SQL→answer helper using Vultr Serverless Inference.

Prefer `agent.run_agent_query` for the CLI / thin API path. This module keeps
the older two-step generate-SQL then summarize flow on the same Vultr client.
"""

from __future__ import annotations

from pathlib import Path

from llm_client import chat_completion, get_llm_model

try:
    from dotenv import load_dotenv

    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        load_dotenv()
except ImportError:
    pass

# Reuse the agent Phase 0 read-only / owner-scoped SQL boundary (never run
# model-authored SQL on a writable connection).
from agent import execute_sql_query

# Database schema summary so the AI knows what columns exist.
# Matches DATABASE.md single-athlete shape; user_id is optional ownership metadata.
DB_SCHEMA = """
Table: activities
Columns:
- id (INTEGER PRIMARY KEY)
- name (TEXT)
- sport_type (TEXT, e.g. 'Ride', 'Run', 'Swim', 'VirtualRide')
- distance_meters (REAL)
- moving_time_seconds (INTEGER)
- total_elevation_gain (REAL)
- start_date (TEXT, ISO format e.g. '2026-08-01T10:00:00Z')
- average_heartrate (REAL)
- max_heartrate (REAL)
- average_watts (REAL)
- suffer_score (REAL)
- user_id (INTEGER, OPTIONAL — omitted on classic single-athlete DBs; when present,
  the read-only executor scopes to AEROSYNC_OWNER_USER_ID or the sole distinct user_id)

Single-athlete MVP: do NOT filter on user_id unless the question explicitly needs it.
Never SELECT GPS/route/stream or credential fields.
"""


def _completion_text(prompt: str) -> str:
    response = chat_completion(
        [{"role": "user", "content": prompt}],
        model=get_llm_model(),
    )
    content = response.choices[0].message.content
    return (content or "").strip()


def generate_sql(user_question: str) -> str:
    prompt = f"""
You are a database expert. Given the following SQLite table schema:
{DB_SCHEMA}

Translate the user's natural language question into a VALID SQLite SELECT query.
Return ONLY the raw SQL query string inside executable form. Do NOT use markdown code blocks like ```sql ... ```, do not include explanations or preambles.
Privacy: select only columns needed for the question; never select GPS/route or credential fields.

User Question: {user_question}
"""
    sql = _completion_text(prompt)
    return sql.replace("```sql", "").replace("```", "").strip()


def execute_query(sql: str):
    """Run model-generated SQL only through the guarded read-only agent path."""
    return execute_sql_query(sql)


def _is_sql_boundary_message(raw) -> bool:
    """True when execute_query returned a guard refusal/error, not row data."""
    if not isinstance(raw, str):
        return False
    prefixes = ("Rejected:", "Refused:", "Database error:")
    return raw.startswith(prefixes)


def ask_aerosync(question: str):
    print(f"\nUser Question: '{question}'")

    # 1. Generate SQL
    sql_query = generate_sql(question)
    print(f"Generated SQL: {sql_query}")

    # 2. Execute SQL on local database (read-only / owner-aware)
    raw_data = execute_query(sql_query)
    print(f"Raw Data Output: {raw_data}")

    if _is_sql_boundary_message(raw_data):
        # Do not feed refusals into the answer model as if they were metrics.
        print(f"\nAeroSync AI Answer:\n{raw_data}")
        return raw_data

    # 3. Format into a human-friendly response
    answer_prompt = f"""
The user asked: "{question}"
The database returned this raw data: {raw_data}

Provide a clean, concise, direct response answering the user's question based on the data.
Conversions to keep in mind:
- Convert meters to kilometers (meters / 1000).
- Convert moving_time_seconds to minutes or hours.
Do not invent credentials, GPS, or identifiers that are not in the data.
"""
    final_text = _completion_text(answer_prompt)
    print(f"\nAeroSync AI Answer:\n{final_text}")
    return final_text


if __name__ == "__main__":
    import sys

    question = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "How many total kilometers have I logged across all activities?"
    )
    ask_aerosync(question)
