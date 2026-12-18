import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, Any
from profile_manager import get_athlete_profile
from agent import run_agent_query

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def resolve_db_path() -> str:
    return (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "aerosync.db"


def fetch_recent_summary_stats(days: int = 7) -> Dict[str, Any]:
    """Aggregates athletic metrics from aerosync.db over recent activities."""
    conn = sqlite3.connect(resolve_db_path())
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get overall sport totals
    query = """
    SELECT 
        sport_type,
        COUNT(*) as activity_count,
        SUM(distance_meters) as total_distance_m,
        SUM(moving_time_seconds) as total_time_s,
        SUM(total_elevation_gain) as total_elevation_m,
        AVG(average_watts) as avg_watts,
        MAX(average_watts) as peak_watts
    FROM activities
    GROUP BY sport_type
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()

    sport_breakdown = {}
    total_moving_time_s = 0
    total_distance_m = 0.0

    for r in rows:
        sport = r["sport_type"] or "Unknown"
        time_s = r["total_time_s"] or 0
        dist_m = r["total_distance_m"] or 0.0
        
        total_moving_time_s += time_s
        total_distance_m += dist_m

        sport_breakdown[sport] = {
            "count": r["activity_count"],
            "distance_km": round(dist_m / 1000.0, 2),
            "moving_time_hours": round(time_s / 3600.0, 2),
            "elevation_gain_m": round(r["total_elevation_m"] or 0.0, 1),
            "avg_watts": round(r["avg_watts"], 1) if r["avg_watts"] else None,
            "peak_watts": round(r["peak_watts"], 1) if r["peak_watts"] else None
        }

    return {
        "timeframe_days": days,
        "total_moving_time_hours": round(total_moving_time_s / 3600.0, 2),
        "total_distance_km": round(total_distance_m / 1000.0, 2),
        "sport_breakdown": sport_breakdown
    }

def generate_weekly_digest(days: int = 7) -> str:
    """Combines hard database stats with Vultr LLM reasoning for a structured digest."""
    stats = fetch_recent_summary_stats(days=days)
    profile = get_athlete_profile()

    prompt = f"""
Generate an executive Weekly Athlete Digest for {profile['name']}.

RAW AGGREGATE STATS (Database Totals — summaries/metrics only):
- Total Moving Time: {stats['total_moving_time_hours']} hours
- Total Distance: {stats['total_distance_km']} km
- Sport Breakdown: {stats['sport_breakdown']}

ATHLETE TARGET CONTEXT:
- FTP: {profile['ftp']} W (~{round(profile['ftp']/profile['weight_kg'], 2)} W/kg)
- Primary Sports: {profile['preferred_sports']}

FORMAT YOUR RESPONSE WITH THESE EXACT SECTIONS:
1. Executive Summary & Training Load
2. Swimming & Cycling Breakdown
3. Key Coaching Insights & Next Week Recommendations
Keep it concise, punchy, and highly analytical.
Do not invent GPS, routes, credentials, or raw stream data.
"""
    return run_agent_query(prompt, session_id="weekly_digest_session")

if __name__ == "__main__":
    print(generate_weekly_digest())
