import sqlite3
import os
from typing import Dict, Any, Optional

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def resolve_db_path() -> str:
    # Treat blank .env values (from .env.example) as unset.
    return (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "aerosync.db"


def get_db_connection():
    conn = sqlite3.connect(resolve_db_path())
    conn.row_factory = sqlite3.Row
    return conn

def get_athlete_profile() -> Dict[str, Any]:
    """Retrieves the primary athlete profile."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM athlete_profile WHERE id = 1")
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return {
        "id": 1,
        "name": "Athlete",
        "age": 18,
        "weight_kg": 70.0,
        "height_cm": 175.0,
        "ftp": 200.0,
        "preferred_sports": "swimming,cycling"
    }

def update_athlete_profile(
    name: Optional[str] = None,
    age: Optional[int] = None,
    weight_kg: Optional[float] = None,
    height_cm: Optional[float] = None,
    ftp: Optional[float] = None,
    preferred_sports: Optional[str] = None
) -> Dict[str, Any]:
    """Updates fields on the athlete profile."""
    current = get_athlete_profile()

    new_name = name if name is not None else current["name"]
    new_age = age if age is not None else current["age"]
    new_weight = weight_kg if weight_kg is not None else current["weight_kg"]
    new_height = height_cm if height_cm is not None else current["height_cm"]
    new_ftp = ftp if ftp is not None else current["ftp"]
    new_sports = preferred_sports if preferred_sports is not None else current["preferred_sports"]

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE athlete_profile
        SET name = ?, age = ?, weight_kg = ?, height_cm = ?, ftp = ?, preferred_sports = ?
        WHERE id = 1
    """, (new_name, new_age, new_weight, new_height, new_ftp, new_sports))
    conn.commit()
    conn.close()

    return get_athlete_profile()

def build_athlete_prompt_context() -> str:
    """Formats athlete profile into a prompt context block for the LLM system instruction."""
    p = get_athlete_profile()
    w_kg = round(p["ftp"] / p["weight_kg"], 2) if p["weight_kg"] and p["ftp"] else 0.0

    return f"""
ATHLETE PROFILE & BIOMETRICS:
- Name: {p['name']}
- Age: {p['age']} years old
- Weight: {p['weight_kg']} kg | Height: {p['height_cm']} cm
- Cycling Functional Threshold Power (FTP): {p['ftp']} W (~{w_kg} W/kg)
- Primary Sports / Focus Disciplines: {p['preferred_sports']}
"""
