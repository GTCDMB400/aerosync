import os
import sys

import requests
import sqlite3

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# Never hardcode tokens — set STRAVA_ACCESS_TOKEN in the environment or .env.
ACCESS_TOKEN = os.getenv("STRAVA_ACCESS_TOKEN")
if not ACCESS_TOKEN:
    raise SystemExit(
        "Missing STRAVA_ACCESS_TOKEN. Copy .env.example to .env and set values locally."
    )


def fetch_and_save_all_activities():
    url = "https://www.strava.com/api/v3/athlete/activities"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}

    db_path = (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "aerosync.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    page = 1
    total_inserted = 0
    sync_failed = False

    while True:
        print(f"Fetching page {page} from Strava...")
        params = {"per_page": 200, "page": page}
        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            print(
                f"Failed to fetch page {page}. Error {response.status_code}: {response.text}"
            )
            sync_failed = True
            break

        activities = response.json()

        # If Strava returns an empty list, we've reached the end of your history!
        if not activities:
            break

        for act in activities:
            cursor.execute(
                """
            INSERT OR REPLACE INTO activities (
                id, name, sport_type, distance_meters, moving_time_seconds,
                total_elevation_gain, start_date, average_heartrate,
                max_heartrate, average_watts, suffer_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    act.get("id"),
                    act.get("name"),
                    act.get("sport_type") or act.get("type"),
                    act.get("distance"),
                    act.get("moving_time"),
                    act.get("total_elevation_gain"),
                    act.get("start_date"),  # UTC ISO timestamp from Strava
                    act.get("average_heartrate"),
                    act.get("max_heartrate"),
                    act.get("average_watts"),
                    act.get("suffer_score"),
                ),
            )
            total_inserted += 1

        print(f"Synced {len(activities)} activities from page {page}...")
        page += 1

    conn.commit()
    conn.close()
    if sync_failed:
        print(
            f"\nSync stopped early after writing {total_inserted} activities to {db_path}."
        )
        sys.exit(1)
    print(
        f"\nAll done! Successfully synced {total_inserted} total activities into {db_path}."
    )


if __name__ == "__main__":
    fetch_and_save_all_activities()
