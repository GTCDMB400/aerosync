from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User, Activity

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/summary")
def get_analytics_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    activities = db.query(Activity).filter(Activity.user_id == current_user.id).all()
    
    total_dist_km = sum(a.distance_km for a in activities if a.distance_km)
    total_seconds = sum(a.moving_time_sec for a in activities if a.moving_time_sec)
    
    breakdown = {}
    power_count = 0
    hr_count = 0
    
    for act in activities:
        sport = act.type or "Other"
        breakdown[sport] = breakdown.get(sport, 0) + 1
        
        if act.avg_watts is not None and act.avg_watts > 0:
            power_count += 1
        if act.avg_hr is not None and act.avg_hr > 0:
            hr_count += 1
            
    return {
        "activity_count": len(activities),
        "total_distance_km": round(total_dist_km, 1),
        "total_training_hours": round(total_seconds / 3600.0, 1),
        "sport_breakdown": breakdown,
        "power_activities": power_count,
        "heart_rate_activities": hr_count
    }
