import os
import requests
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, StravaToken, Activity
from backend.auth import get_current_user

router = APIRouter(prefix="/api/strava", tags=["strava"])

STRAVA_CLIENT_ID = os.getenv("STRAVA_CLIENT_ID", "")
STRAVA_CLIENT_SECRET = os.getenv("STRAVA_CLIENT_SECRET", "")
STRAVA_REDIRECT_URI = os.getenv("STRAVA_REDIRECT_URI", "http://127.0.0.1:8000/api/strava/callback")

@router.get("/connect")
def get_strava_auth_url(current_user: User = Depends(get_current_user)):
    scope = "read,activity:read_all"
    url = (
        f"https://www.strava.com/oauth/authorize?client_id={STRAVA_CLIENT_ID}"
        f"&response_type=code&redirect_uri={STRAVA_REDIRECT_URI}"
        f"&approval_prompt=force&scope={scope}&state={current_user.id}"
    )
    return {"auth_url": url}

@router.get("/callback")
def strava_callback(
    code: str = Query(...),
    state: int = Query(...),
    db: Session = Depends(get_db)
):
    res = requests.post(
        "https://www.strava.com/oauth/token",
        data={
            "client_id": STRAVA_CLIENT_ID,
            "client_secret": STRAVA_CLIENT_SECRET,
            "code": code,
            "grant_type": "authorization_code",
        },
    )
    if res.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to exchange code with Strava")

    data = res.json()
    user_id = state

    token_entry = db.query(StravaToken).filter(StravaToken.user_id == user_id).first()
    if not token_entry:
        token_entry = StravaToken(user_id=user_id)

    token_entry.athlete_id = data["athlete"]["id"]
    token_entry.access_token = data["access_token"]
    token_entry.refresh_token = data["refresh_token"]
    token_entry.expires_at = data["expires_at"]

    db.add(token_entry)
    db.commit()

    return {"status": "success", "message": "Strava connected successfully", "athlete_id": data["athlete"]["id"]}

def get_valid_strava_token(token_entry: StravaToken, db: Session) -> str:
    if datetime.utcnow().timestamp() >= token_entry.expires_at:
        res = requests.post(
            "https://www.strava.com/oauth/token",
            data={
                "client_id": STRAVA_CLIENT_ID,
                "client_secret": STRAVA_CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": token_entry.refresh_token,
            },
        )
        if res.status_code == 200:
            data = res.json()
            token_entry.access_token = data["access_token"]
            token_entry.refresh_token = data["refresh_token"]
            token_entry.expires_at = data["expires_at"]
            db.commit()
    return token_entry.access_token

@router.post("/sync")
def sync_strava_activities(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    token_entry = db.query(StravaToken).filter(StravaToken.user_id == current_user.id).first()
    if not token_entry:
        raise HTTPException(status_code=400, detail="Strava account not linked")

    access_token = get_valid_strava_token(token_entry, db)
    headers = {"Authorization": f"Bearer {access_token}"}
    
    res = requests.get("https://www.strava.com/api/v3/athlete/activities?per_page=30", headers=headers)
    if res.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to fetch activities from Strava")

    activities_data = res.json()
    synced_count = 0

    for act in activities_data:
        existing = db.query(Activity).filter(Activity.strava_activity_id == act["id"]).first()
        start_dt = datetime.strptime(act["start_date"], "%Y-%m-%dT%H:%M:%SZ")
        
        if not existing:
            new_act = Activity(
                user_id=current_user.id,
                strava_activity_id=act["id"],
                name=act["name"],
                type=act["type"],
                distance=act.get("distance", 0.0),
                moving_time=act.get("moving_time", 0),
                elapsed_time=act.get("elapsed_time", 0),
                total_elevation_gain=act.get("total_elevation_gain", 0.0),
                average_speed=act.get("average_speed", 0.0),
                max_speed=act.get("max_speed", 0.0),
                average_watts=act.get("average_watts"),
                average_heartrate=act.get("average_heartrate"),
                max_heartrate=act.get("max_heartrate"),
                start_date=start_dt,
            )
            db.add(new_act)
            synced_count += 1

    db.commit()
    return {"status": "success", "new_activities_synced": synced_count}
