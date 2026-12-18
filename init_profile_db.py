import sqlite3
import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def resolve_db_path() -> str:
    return (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "aerosync.db"


def init_athlete_profile_table():
    conn = sqlite3.connect(resolve_db_path())
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS athlete_profile (
        id INTEGER PRIMARY KEY DEFAULT 1,
        name TEXT,
        age INTEGER,
        weight_kg REAL,
        height_cm REAL,
        ftp REAL,
        preferred_sports TEXT,
        CHECK (id = 1)
    );
    """)

    cursor.execute("SELECT COUNT(*) FROM athlete_profile")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO athlete_profile (id, name, age, weight_kg, height_cm, ftp, preferred_sports)
        VALUES (1, 'Athlete', 30, 70.0, 175.0, 200.0, 'swimming,cycling')
        """)
        print("[+] Seeded default athlete profile.")

    conn.commit()
    conn.close()
    print("[+] athlete_profile table ready.")

if __name__ == "__main__":
    init_athlete_profile_table()
