"""
AeroSync AI — Deterministic Database Tools & Athlete Intelligence Analytics
"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "./aerosync.db"

def _get_db_connection():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database file not found at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_total_volume(type: str = None) -> str:
    """Calculates cumulative distance, moving time, and total activity count."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        
        if type:
            cursor.execute(
                "SELECT SUM(distance), SUM(moving_time), COUNT(*) "
                "FROM activities WHERE LOWER(type) = LOWER(?)", 
                (type,)
            )
        else:
            cursor.execute(
                "SELECT SUM(distance), SUM(moving_time), COUNT(*) FROM activities"
            )
            
        row = cursor.fetchone()
        conn.close()
        
        total_meters, total_seconds, count = row[0], row[1], row[2]
        if not count or count == 0:
            sport_msg = f" for '{type}'" if type else ""
            return f"No training activities found in database{sport_msg}."
            
        total_km = round((total_meters or 0) / 1000.0, 2)
        total_hours = round((total_seconds or 0) / 3600.0, 2)
        label = type if type else "all sports"
        return f"Total volume for {label}: {total_km} km over {total_hours} moving hours across {count} activities."
        
    except Exception as e:
        return f"Error querying training volume: {str(e)}"

def get_average_power(type: str = "Ride", limit: int = 10) -> str:
    """Calculates average watts across recent activities containing valid power data."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT AVG(average_watts), COUNT(*) FROM ("
            "    SELECT average_watts FROM activities "
            "    WHERE LOWER(type) = LOWER(?) AND average_watts IS NOT NULL "
            "    ORDER BY start_date DESC LIMIT ?"
            ")", (type, limit)
        )
        row = cursor.fetchone()
        cursor.execute("SELECT COUNT(*) FROM activities WHERE LOWER(type) = LOWER(?)", (type,))
        total_sport_count = cursor.fetchone()[0]
        conn.close()
        
        avg_watts, power_count = row[0], row[1]
        if total_sport_count == 0:
            return f"No '{type}' activities logged in the database."
        if not power_count or power_count == 0 or avg_watts is None:
            return f"Found {total_sport_count} '{type}' activities, but NONE contain recorded power data."
            
        return f"Average power across the last {power_count} {type} activities: {round(avg_watts, 1)} W."
        
    except Exception as e:
        return f"Error querying power metrics: {str(e)}"

def get_best_activity(metric: str = "distance", type: str = None) -> str:
    """Finds the top single activity based on distance or peak average power."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        col = "average_watts" if metric.lower() == "power" else "distance"
        
        query = f"SELECT name, type, distance, moving_time, average_watts, average_heartrate, start_date FROM activities WHERE {col} IS NOT NULL"
        params = []
        if type:
            query += " AND LOWER(type) = LOWER(?)"
            params.append(type)
        query += f" ORDER BY {col} DESC LIMIT 1"
        
        cursor.execute(query, params)
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return f"No activity found with valid {metric} data."
            
        power_str = f" | Avg Power: {round(row['average_watts'], 1)} W" if row['average_watts'] is not None else ""
        hr_str = f" | Avg HR: {round(row['average_heartrate'], 1)} bpm" if row['average_heartrate'] is not None else ""
        
        return (
            f"Best Activity by {metric.title()} ({row['type']}): '{row['name']}' on {row['start_date'][:10]} | "
            f"Distance: {round((row['distance'] or 0)/1000.0, 2)} km | Duration: {round((row['moving_time'] or 0)/60.0, 1)} min"
            f"{power_str}{hr_str}"
        )
    except Exception as e:
        return f"Error fetching peak activity: {str(e)}"

def get_sport_breakdown() -> str:
    """Returns a breakdown of activity counts and cumulative distance grouped by sport type."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT type, COUNT(*), SUM(distance) FROM activities GROUP BY type")
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            return "No activities found in database."
        return " | ".join([f"{r[0]}: {r[1]} activities ({round((r[2] or 0)/1000.0, 1)} km)" for r in rows])
    except Exception as e:
        return f"Error fetching sport breakdown: {str(e)}"

def get_training_trends(days_window: int = 30) -> str:
    """Analyzes training trends comparing the recent window against prior window."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT MAX(start_date) FROM activities")
        latest_date_str = cursor.fetchone()[0]
        if latest_date_str:
            ref_date = datetime.strptime(latest_date_str[:10], "%Y-%m-%d")
        else:
            ref_date = datetime.utcnow()
            
        recent_start = (ref_date - timedelta(days=days_window)).strftime("%Y-%m-%d")
        prior_start = (ref_date - timedelta(days=days_window * 2)).strftime("%Y-%m-%d")
        
        cursor.execute(
            "SELECT type, SUM(distance), COUNT(*) FROM activities "
            "WHERE start_date >= ? GROUP BY type", (recent_start,)
        )
        recent_data = {r[0]: {"dist": r[1] or 0, "count": r[2]} for r in cursor.fetchall()}
        
        cursor.execute(
            "SELECT type, SUM(distance), COUNT(*) FROM activities "
            "WHERE start_date >= ? AND start_date < ? GROUP BY type", (prior_start, recent_start)
        )
        prior_data = {r[0]: {"dist": r[1] or 0, "count": r[2]} for r in cursor.fetchall()}
        conn.close()
        
        all_sports = set(recent_data.keys()).union(set(prior_data.keys()))
        if not all_sports:
            return "Insufficient activity history to compute training trends."
            
        summary_lines = []
        for sport in sorted(all_sports):
            rec_dist = recent_data.get(sport, {}).get("dist", 0) / 1000.0
            pri_dist = prior_data.get(sport, {}).get("dist", 0) / 1000.0
            rec_cnt = recent_data.get(sport, {}).get("count", 0)
            
            if pri_dist > 0:
                pct_change = round(((rec_dist - pri_dist) / pri_dist) * 100, 1)
                change_str = f"{'+' if pct_change >= 0 else ''}{pct_change}%"
            else:
                change_str = "NEW / +100%" if rec_dist > 0 else "0%"
                
            summary_lines.append(f"- {sport}: {round(rec_dist, 1)} km ({rec_cnt} sessions) | {change_str} vs prior {days_window}d")
            
        return f"Training Trend Analysis (Last {days_window} days vs Prior {days_window} days relative to {ref_date.strftime('%Y-%m-%d')}):\n" + "\n".join(summary_lines)
        
    except Exception as e:
        return f"Error computing training trends: {str(e)}"

# Day 5 Task 2: Advanced Athlete Intelligence Tools

def analyze_training_load(days_window: int = 30) -> str:
    """Analyzes training load metrics including time, session count, weekly volume, and percentage changes."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT MAX(start_date) FROM activities")
        latest_str = cursor.fetchone()[0]
        ref_date = datetime.strptime(latest_str[:10], "%Y-%m-%d") if latest_str else datetime.utcnow()
        
        recent_start = (ref_date - timedelta(days=days_window)).strftime("%Y-%m-%d")
        prior_start = (ref_date - timedelta(days=days_window * 2)).strftime("%Y-%m-%d")
        
        cursor.execute(
            "SELECT SUM(moving_time), SUM(distance), COUNT(*) FROM activities WHERE start_date >= ?", 
            (recent_start,)
        )
        rec = cursor.fetchone()
        rec_time, rec_dist, rec_cnt = rec[0] or 0, rec[1] or 0, rec[2] or 0
        
        cursor.execute(
            "SELECT SUM(moving_time), SUM(distance), COUNT(*) FROM activities WHERE start_date >= ? AND start_date < ?", 
            (prior_start, recent_start)
        )
        pri = cursor.fetchone()
        pri_time = pri[0] or 0
        
        conn.close()
        
        time_change_pct = round(((rec_time - pri_time) / pri_time) * 100, 1) if pri_time > 0 else 100.0
        sign = "+" if time_change_pct >= 0 else ""
        
        weekly_hours = round((rec_time / 3600.0) / (days_window / 7.0), 1)
        
        return (
            f"Training Load Summary (Last {days_window} Days):\n"
            f"- Total Training Time: {round(rec_time / 3600.0, 1)} hrs ({sign}{time_change_pct}% vs prior {days_window}d)\n"
            f"- Weekly Volume Rate: ~{weekly_hours} hrs/week\n"
            f"- Total Sessions: {rec_cnt} activities\n"
            f"- Cumulative Distance: {round(rec_dist / 1000.0, 1)} km\n"
            f"Observation: Training frequency is {'higher' if time_change_pct > 0 else 'lower or steady'} compared to the prior block."
        )
    except Exception as e:
        return f"Error analyzing training load: {str(e)}"

def get_personal_records() -> str:
    """Finds key personal records across all logged sports: longest ride, longest swim, highest power, fastest pace."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        
        # Longest Ride
        cursor.execute("SELECT name, distance, start_date FROM activities WHERE LOWER(type) = 'ride' ORDER BY distance DESC LIMIT 1")
        long_ride = cursor.fetchone()
        
        # Longest Swim
        cursor.execute("SELECT name, distance, start_date FROM activities WHERE LOWER(type) = 'swim' ORDER BY distance DESC LIMIT 1")
        long_swim = cursor.fetchone()
        
        # Peak Power
        cursor.execute("SELECT name, average_watts, start_date FROM activities WHERE average_watts IS NOT NULL AND LOWER(type) IN ('ride', 'virtualride') ORDER BY average_watts DESC LIMIT 1")
        peak_pow = cursor.fetchone()
        
        conn.close()
        
        lines = ["Personal Records Summary:"]
        if long_ride:
            lines.append(f"- Longest Ride: '{long_ride['name']}' ({round(long_ride['distance']/1000.0, 2)} km on {long_ride['start_date'][:10]})")
        if long_swim:
            lines.append(f"- Longest Swim: '{long_swim['name']}' ({round(long_swim['distance']/1000.0, 2)} km on {long_swim['start_date'][:10]})")
        if peak_pow:
            lines.append(f"- Highest Average Power: '{peak_pow['name']}' ({round(peak_pow['average_watts'], 1)} W on {peak_pow['start_date'][:10]})")
            
        return "\n".join(lines) if len(lines) > 1 else "No personal record data found."
    except Exception as e:
        return f"Error fetching personal records: {str(e)}"

def compare_periods(days: int = 7) -> str:
    """Compares the last N days directly against the preceding N days across distance, time, sessions, and power."""
    try:
        conn = _get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT MAX(start_date) FROM activities")
        latest_str = cursor.fetchone()[0]
        ref_date = datetime.strptime(latest_str[:10], "%Y-%m-%d") if latest_str else datetime.utcnow()
        
        p1_start = (ref_date - timedelta(days=days)).strftime("%Y-%m-%d")
        p2_start = (ref_date - timedelta(days=days * 2)).strftime("%Y-%m-%d")
        
        cursor.execute(
            "SELECT SUM(distance), SUM(moving_time), COUNT(*), AVG(average_watts) "
            "FROM activities WHERE start_date >= ?", (p1_start,)
        )
        r1 = cursor.fetchone()
        
        cursor.execute(
            "SELECT SUM(distance), SUM(moving_time), COUNT(*), AVG(average_watts) "
            "FROM activities WHERE start_date >= ? AND start_date < ?", (p2_start, p1_start)
        )
        r2 = cursor.fetchone()
        
        conn.close()
        
        d1, t1, c1, w1 = r1[0] or 0, r1[1] or 0, r1[2] or 0, r1[3]
        d2, t2, c2, w2 = r2[0] or 0, r2[1] or 0, r2[2] or 0, r2[3]
        
        w1_str = f"{round(w1, 1)} W" if w1 else "N/A"
        w2_str = f"{round(w2, 1)} W" if w2 else "N/A"
        
        return (
            f"Comparison: Last {days} Days vs Previous {days} Days:\n"
            f"- Distance: {round(d1/1000.0, 1)} km (vs {round(d2/1000.0, 1)} km)\n"
            f"- Moving Time: {round(t1/3600.0, 1)} hrs (vs {round(t2/3600.0, 1)} hrs)\n"
            f"- Sessions: {c1} activities (vs {c2} activities)\n"
            f"- Average Power: {w1_str} (vs {w2_str})"
        )
    except Exception as e:
        return f"Error comparing training periods: {str(e)}"


# Controlled parameterized tools (deterministic Python; no model-authored SQL).
# Prefer these over open SQL when extending the agent tool surface.
AEROSYNC_TOOLS = [
    get_total_volume,
    get_average_power,
    get_best_activity,
    get_sport_breakdown,
    get_training_trends,
    analyze_training_load,
    get_personal_records,
    compare_periods
]

TOOL_MAP = {
    "get_total_volume": get_total_volume,
    "get_average_power": get_average_power,
    "get_best_activity": get_best_activity,
    "get_sport_breakdown": get_sport_breakdown,
    "get_training_trends": get_training_trends,
    "analyze_training_load": analyze_training_load,
    "get_personal_records": get_personal_records,
    "compare_periods": compare_periods
}
