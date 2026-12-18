import sqlite3

def init_db():
    conn = sqlite3.connect('aerosync.db')
    cursor = conn.cursor()

    # 1. Primary activities table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS activities (
        id INTEGER PRIMARY KEY,
        name TEXT,
        sport_type TEXT,
        distance_meters REAL,
        moving_time_seconds INTEGER,
        total_elevation_gain REAL,
        start_date TEXT,
        average_speed REAL,
        average_watts REAL,
        max_watts REAL,
        average_heartrate REAL,
        max_heartrate REAL,
        calories REAL,
        suffer_score REAL
    )
    ''')

    # 2. Time-series streams table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS activity_streams (
        activity_id INTEGER,
        time_seconds INTEGER,
        watts REAL,
        heartrate INTEGER,
        cadence INTEGER,
        FOREIGN KEY(activity_id) REFERENCES activities(id)
    )
    ''')

    # 3. Derived athletic metrics table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS activity_metrics (
        activity_id INTEGER PRIMARY KEY,
        normalized_power REAL,
        intensity_factor REAL,
        training_stress_score REAL,
        FOREIGN KEY(activity_id) REFERENCES activities(id)
    )
    ''')

    conn.commit()
    conn.close()
    print("✅ AeroSync DB schema successfully initialized!")

if __name__ == "__main__":
    init_db()
