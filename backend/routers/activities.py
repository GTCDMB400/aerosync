from fastapi import APIRouter, Depends, Query
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User, Activity

router = APIRouter(prefix="/api/activities", tags=["activities"])

@router.get("/")
def get_activities(
    limit: int = Query(default=50, ge=1, le=500),
    sport: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Activity).filter(Activity.user_id == current_user.id)
    
    if sport:
        query = query.filter(Activity.type == sport)
        
    activities = query.order_by(Activity.start_date.desc()).limit(limit).all()
    
    return [
        {
            "id": a.id,
            "name": a.name,
            "type": a.type,
            "distance_km": a.distance_km,
            "moving_time_min": round(a.moving_time_sec / 60.0) if a.moving_time_sec else 0,
            "elevation_gain_m": a.elevation_gain_m,
            "avg_watts": a.avg_watts,
            "avg_hr": a.avg_hr,
            "start_date": a.start_date.strftime("%Y-%m-%d") if a.start_date else None
        }
        for a in activities
    ]
