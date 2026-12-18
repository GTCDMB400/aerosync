import sqlite3
import os

DB_PATH = "/opt/aerosync/aerosync.db" if os.path.exists("/opt/aerosync/aerosync.db") else "aerosync.db"

def init_athlete_profile_table():
    conn = sqlite3.connect(DB_PATH)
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
        VALUES (1, 'George Wei', 17, 68.0, 180.0, 250.0, 'swimming,cycling')
        """)
        print("[+] Seeded default athlete profile.")

    conn.commit()
    conn.close()
    print("[+] athlete_profile table ready.")

if __name__ == "__main__":
    init_athlete_profile_table()
