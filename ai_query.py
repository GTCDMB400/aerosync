import os
import sqlite3
from google import genai

# Initialize Gemini Client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Database schema summary so the AI knows what columns exist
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
"""

def generate_sql(user_question: str) -> str:
    prompt = f"""
You are a database expert. Given the following SQLite table schema:
{DB_SCHEMA}

Translate the user's natural language question into a VALID SQLite SELECT query.
Return ONLY the raw SQL query string inside executable form. Do NOT use markdown code blocks like ```sql ... ```, do not include explanations or preambles.

User Question: {user_question}
"""
    response = client.models.generate_content(
        model='gemini-flash-latest',
        contents=prompt,
    )
    # Clean up any residual markdown formatting if returned
    sql = response.text.strip().replace("```sql", "").replace("```", "").strip()
    return sql

def execute_query(sql: str):
    conn = sqlite3.connect('aerosync.db')
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        results = cursor.fetchall()
        conn.close()
        return results
    except Exception as e:
        conn.close()
        return f"SQL Error: {e}"

def ask_aerosync(question: str):
    print(f"\nUser Question: '{question}'")
    
    # 1. Generate SQL
    sql_query = generate_sql(question)
    print(f"Generated SQL: {sql_query}")
    
    # 2. Execute SQL on local database
    raw_data = execute_query(sql_query)
    print(f"Raw Data Output: {raw_data}")
    
    # 3. Format into a human-friendly response
    answer_prompt = f"""
The user asked: "{question}"
The database returned this raw data: {raw_data}

Provide a clean, concise, direct response answering the user's question based on the data.
Conversions to keep in mind:
- Convert meters to kilometers (meters / 1000).
- Convert moving_time_seconds to minutes or hours.
"""
    final_response = client.models.generate_content(
        model='gemini-flash-latest',
        contents=answer_prompt,
    )
    print(f"\nAeroSync AI Answer:\n{final_response.text}")

if __name__ == "__main__":
    import sys
    question = sys.argv[1] if len(sys.argv) > 1 else "How many total kilometers have I logged across all activities?"
    ask_aerosync(question)
