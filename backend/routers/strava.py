from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User, StravaToken

router = APIRouter(prefix="/api/strava", tags=["strava"])

@router.get("/status")
def get_strava_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    token = db.query(StravaToken).filter(StravaToken.user_id == current_user.id).first()
    if not token:
        return {"connected": False}
        
    return {
        "connected": True,
        "athlete_id": token.athlete_id,
        "expires_at": token.expires_at.strftime("%Y-%m-%d %H:%M:%S") if token.expires_at else None
    }
