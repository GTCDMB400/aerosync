from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict
from typing import Optional
from database import get_db
from models import User, UserProfile
from auth import get_current_user

router = APIRouter(prefix="/api/athlete", tags=["profile"])

class ProfileSchema(BaseModel):
    display_name: Optional[str] = None
    dob: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    primary_sport: Optional[str] = None
    secondary_sports: Optional[str] = None
    ftp: Optional[int] = None
    max_hr: Optional[int] = None
    resting_hr: Optional[int] = None
    training_level: Optional[str] = None
    training_goals: Optional[str] = None
    competition_goals: Optional[str] = None
    units: Optional[str] = None
    timezone: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

@router.get("/profile", response_model=ProfileSchema)
def get_athlete_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id, units="metric", timezone="UTC")
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

@router.patch("/profile", response_model=ProfileSchema)
def update_athlete_profile(
    data: ProfileSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id, units="metric", timezone="UTC")
        db.add(profile)

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return profile
