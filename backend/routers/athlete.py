from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import json
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User
# Dynamic import to catch the newly patched model
import backend.models as models

router = APIRouter(prefix="/api/athlete", tags=["athlete"])

class AthleteProfileBase(BaseModel):
    display_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    height: Optional[float] = Field(None, ge=0)
    weight: Optional[float] = Field(None, ge=0)
    primary_sport: Optional[str] = None
    secondary_sports: Optional[List[str]] = None
    ftp: Optional[int] = Field(None, ge=0)
    max_heart_rate: Optional[int] = Field(None, ge=0)
    resting_heart_rate: Optional[int] = Field(None, ge=0)
    training_level: Optional[str] = None
    training_goals: Optional[str] = None
    competition_goals: Optional[str] = None
    units: Optional[str] = "metric"
    timezone: Optional[str] = "UTC"

class AthleteProfileUpdate(AthleteProfileBase):
    pass

class AthleteProfileResponse(AthleteProfileBase):
    user_id: int
    created_at: str
    updated_at: str

def get_or_create_profile(db: Session, user_id: int):
    profile = db.query(models.AthleteProfile).filter(models.AthleteProfile.user_id == user_id).first()
    if not profile:
        profile = models.AthleteProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

@router.get("/profile", response_model=AthleteProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(db, current_user.id)
    
    sec_sports = []
    if profile.secondary_sports:
        try:
            sec_sports = json.loads(profile.secondary_sports)
        except:
            pass

    return {
        "user_id": profile.user_id,
        "display_name": profile.display_name,
        "date_of_birth": profile.date_of_birth,
        "height": profile.height,
        "weight": profile.weight,
        "primary_sport": profile.primary_sport,
        "secondary_sports": sec_sports,
        "ftp": profile.ftp,
        "max_heart_rate": profile.max_heart_rate,
        "resting_heart_rate": profile.resting_heart_rate,
        "training_level": profile.training_level,
        "training_goals": profile.training_goals,
        "competition_goals": profile.competition_goals,
        "units": profile.units,
        "timezone": profile.timezone,
        "created_at": profile.created_at.strftime("%Y-%m-%dT%H:%M:%SZ") if profile.created_at else "",
        "updated_at": profile.updated_at.strftime("%Y-%m-%dT%H:%M:%SZ") if profile.updated_at else "",
    }

@router.patch("/profile", response_model=AthleteProfileResponse)
def update_profile(
    payload: AthleteProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_or_create_profile(db, current_user.id)
    
    update_data = payload.dict(exclude_unset=True)
    if 'secondary_sports' in update_data and update_data['secondary_sports'] is not None:
        update_data['secondary_sports'] = json.dumps(update_data['secondary_sports'])

    for key, value in update_data.items():
        setattr(profile, key, value)
        
    profile.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(profile)
    
    return get_profile(current_user, db)
