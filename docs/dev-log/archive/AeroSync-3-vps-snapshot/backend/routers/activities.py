from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, Activity
from backend.auth import get_current_user

router = APIRouter(prefix="/api/activities", tags=["activities"])

@router.get("/")
def get_user_activities(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    activities = db.query(Activity).filter(Activity.user_id == current_user.id).order_by(Activity.start_date.desc()).all()
    return [
        {
            "id": a.id,
            "strava_id": a.strava_activity_id,
            "name": a.name,
            "type": a.type,
            "distance_km": round(a.distance / 1000.0, 2) if a.distance else 0,
            "moving_time_min": round(a.moving_time / 60.0, 1) if a.moving_time else 0,
            "elevation_gain_m": a.total_elevation_gain,
            "avg_watts": a.average_watts,
            "avg_hr": a.average_heartrate,
            "start_date": a.start_date.isoformat(),
        }
        for a in activities
    ]
