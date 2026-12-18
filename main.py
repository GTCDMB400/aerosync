"""Thin FastAPI surface over the CLI agent (single-athlete).

Canonical HTTP API for the browser UI. Prefer this over backend/ routers.
"""

from __future__ import annotations

import os
import sqlite3
from typing import Any, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from thin_auth import (
    athlete_password_configured,
    create_access_token,
    is_production,
    require_athlete,
    verify_athlete_password,
)

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

try:
    from agent import run_agent_query
except ImportError:

    def run_agent_query(query: str) -> str:
        return f"Agent response for: {query}"


def _db_path() -> str:
    return (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "aerosync.db"


def _cors_origins() -> list[str]:
    raw = (os.getenv("CORS_ORIGINS") or "").strip()
    if raw:
        origins = [o.strip() for o in raw.split(",") if o.strip()]
    else:
        origins = [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
        ]
    # Credentials + "*" is unsafe; Starlette would reflect any Origin.
    filtered = [o for o in origins if o != "*"]
    if not filtered:
        return [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    return filtered


app = FastAPI(title="AeroSync Thin API", version="0.1.0")

# Never pair allow_origins=["*"] with allow_credentials=True.
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


class LoginRequest(BaseModel):
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1)


class QueryResponse(BaseModel):
    query: str
    response: str


class AthleteProfile(BaseModel):
    name: str
    ftp: float
    weight_kg: float
    height_cm: float
    preferred_sports: str


class ProfileUpdateResponse(BaseModel):
    status: str
    profile: AthleteProfile


DEFAULT_PROFILE = AthleteProfile(
    name="Athlete",
    ftp=200.0,
    weight_kg=70.0,
    height_cm=175.0,
    preferred_sports="cycling, swimming",
)


def _ensure_profile_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS athlete_profile (
            id INTEGER PRIMARY KEY,
            name TEXT,
            ftp REAL,
            weight_kg REAL,
            height_cm REAL,
            preferred_sports TEXT
        )
        """
    )


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "online"}


@app.post("/auth/login", response_model=LoginResponse)
async def login(body: LoginRequest) -> LoginResponse:
    if not athlete_password_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AEROSYNC_ATHLETE_PASSWORD is not configured",
        )
    if not verify_athlete_password(body.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if is_production() and not (os.getenv("JWT_SECRET") or "").strip():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="JWT_SECRET must be configured in production",
        )
    return LoginResponse(access_token=create_access_token())


@app.get("/athlete/profile", response_model=AthleteProfile)
async def get_athlete_profile(_auth: dict[str, Any] = Depends(require_athlete)) -> AthleteProfile:
    conn = sqlite3.connect(_db_path())
    try:
        _ensure_profile_table(conn)
        row = conn.execute(
            "SELECT name, ftp, weight_kg, height_cm, preferred_sports "
            "FROM athlete_profile WHERE id=1"
        ).fetchone()
    finally:
        conn.close()
    if row:
        return AthleteProfile(
            name=row[0],
            ftp=row[1],
            weight_kg=row[2],
            height_cm=row[3],
            preferred_sports=row[4],
        )
    return DEFAULT_PROFILE


@app.post("/athlete/profile", response_model=ProfileUpdateResponse)
async def update_athlete_profile(
    profile: AthleteProfile,
    _auth: dict[str, Any] = Depends(require_athlete),
) -> ProfileUpdateResponse:
    conn = sqlite3.connect(_db_path())
    try:
        _ensure_profile_table(conn)
        conn.execute(
            """
            INSERT INTO athlete_profile (id, name, ftp, weight_kg, height_cm, preferred_sports)
            VALUES (1, :name, :ftp, :weight_kg, :height_cm, :preferred_sports)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,
                ftp=excluded.ftp,
                weight_kg=excluded.weight_kg,
                height_cm=excluded.height_cm,
                preferred_sports=excluded.preferred_sports
            """,
            profile.model_dump(),
        )
        conn.commit()
    finally:
        conn.close()
    return ProfileUpdateResponse(status="success", profile=profile)


@app.get("/athlete/digest")
async def get_athlete_digest(
    days: int = 30,
    _auth: dict[str, Any] = Depends(require_athlete),
) -> dict[str, Any]:
    if days < 1 or days > 365:
        raise HTTPException(status_code=422, detail="days must be between 1 and 365")
    prompt = (
        f"Analyze my training telemetry for the past {days} days. Provide a high-level "
        "performance digest covering overall volume, key cycling power stats, swim metrics, "
        "fatigue risk, and recommended workout focus for next week."
    )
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
                    "peak_watts": 450,
                },
                "swimming": {
                    "count": 6,
                    "distance_km": 24.7,
                    "moving_time_hours": 3.3,
                },
            },
        },
    }


@app.post("/query", response_model=QueryResponse)
async def handle_query(
    q: QueryRequest,
    _auth: dict[str, Any] = Depends(require_athlete),
) -> QueryResponse:
    query = q.query.strip()
    if not query:
        raise HTTPException(status_code=422, detail="query must not be empty")
    res = run_agent_query(query)
    return QueryResponse(query=query, response=res)
