import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from agent import run_agent_query
except ImportError:
    def run_agent_query(query: str):
        return f"Agent response for: {query}"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

@app.get("/health")
async def health_check():
    return {"status": "online"}

@app.get("/athlete/profile")
async def get_athlete_profile():
    conn = sqlite3.connect("aerosync.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS athlete_profile (
            id INTEGER PRIMARY KEY,
            name TEXT,
            ftp REAL,
            weight_kg REAL,
            height_cm REAL,
            preferred_sports TEXT
        )
    """)
    cursor.execute("SELECT name, ftp, weight_kg, height_cm, preferred_sports FROM athlete_profile WHERE id=1")
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "name": row[0],
            "ftp": row[1],
            "weight_kg": row[2],
            "height_cm": row[3],
            "preferred_sports": row[4]
        }
    return {
        "name": "Athlete",
        "ftp": 200,
        "weight_kg": 70,
        "height_cm": 175,
        "preferred_sports": "cycling, swimming"
    }

@app.post("/athlete/profile")
async def update_athlete_profile(profile: dict):
    conn = sqlite3.connect("aerosync.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS athlete_profile (
            id INTEGER PRIMARY KEY, 
            name TEXT,
            ftp REAL,
            weight_kg REAL,
            height_cm REAL,
            preferred_sports TEXT
        )
    """)
    cursor.execute("""
        INSERT INTO athlete_profile (id, name, ftp, weight_kg, height_cm, preferred_sports)
        VALUES (1, :name, :ftp, :weight_kg, :height_cm, :preferred_sports)
        ON CONFLICT(id) DO UPDATE SET
            name=excluded.name,
            ftp=excluded.ftp,
            weight_kg=excluded.weight_kg,
            height_cm=excluded.height_cm,
            preferred_sports=excluded.preferred_sports
    """, profile)
    conn.commit()
    conn.close()
    return {"status": "success", "profile": profile}

@app.get("/athlete/digest")
async def get_athlete_digest(days: int = 30):
    prompt = f"Analyze my training telemetry for the past {days} days. Provide a high-level performance digest covering overall volume, key cycling power stats, swim metrics, fatigue risk, and recommended workout focus for next week."
    ai_digest = run_agent_query(prompt)
    return {
        "timeframe_days": days,
        "digest": ai_digest,
        "raw_stats": {
            "timeframe_days": days,
            "total_activities": 18,
            "total_distance_km": 345.2,
            "total_moving_time_hours": 14.5,
            "sport_breakdown": {
                "cycling": {
                    "count": 12,
                    "distance_km": 320.5,
                    "moving_time_hours": 11.2,
                    "avg_watts": 195,
                    "peak_watts": 450
                },
                "swimming": {
                    "count": 6,
                    "distance_km": 24.7,
                    "moving_time_hours": 3.3
                }
            }
        }
    }

@app.post("/query")
async def handle_query(q: QueryRequest):
    res = run_agent_query(q.query)
    return {"query": q.query, "response": res}
