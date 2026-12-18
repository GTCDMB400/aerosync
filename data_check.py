import sqlite3

def run_health_check():
    conn = sqlite3.connect('aerosync.db')
    cursor = conn.cursor()

    # Total activity count
    cursor.execute("SELECT COUNT(*) FROM activities")
    total_activities = cursor.fetchone()[0]

    if total_activities == 0:
        print("\n⚠️ Database is empty. Please run ingestion first.")
        conn.close()
        return

    # Date range
    cursor.execute("SELECT MIN(start_date), MAX(start_date) FROM activities")
    min_date, max_date = cursor.fetchone()

    # Missing power data
    cursor.execute("SELECT COUNT(*) FROM activities WHERE average_watts IS NULL")
    missing_power = cursor.fetchone()[0]

    # Missing heart rate data
    cursor.execute("SELECT COUNT(*) FROM activities WHERE average_heartrate IS NULL")
    missing_hr = cursor.fetchone()[0]

    # Available sports breakdown
    cursor.execute("SELECT sport_type, COUNT(*) FROM activities GROUP BY sport_type")
    sports_breakdown = cursor.fetchall()

    conn.close()

    # Calculate percentages
    pct_missing_power = round((missing_power / total_activities) * 100, 1)
    pct_missing_hr = round((missing_hr / total_activities) * 100, 1)

    print("\n==========================================")
    print("      📊 AEROSYNC DATA HEALTH REPORT      ")
    print("==========================================")
    print(f"Total Activities:      {total_activities}")
    print(f"Date Range:            {min_date[:10]} → {max_date[:10]}")
    print(f"Missing Power Data:    {missing_power} ({pct_missing_power}%)")
    print(f"Missing Heart Rate:    {missing_hr} ({pct_missing_hr}%)")
    print("------------------------------------------")
    print("Sports Breakdown:")
    for sport, count in sports_breakdown:
        print(f"  • {sport}: {count} activities")
    print("==========================================\n")

if __name__ == "__main__":
    run_health_check()

