from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from backend.database import get_db
from backend.auth import get_current_user
from backend.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])

class ProfileResponse(BaseModel):
    id: int
    email: str
    display_name: str
    created_at: str

@router.get("/profile", response_model=ProfileResponse)
def get_user_profile(current_user: User = Depends(get_current_user)):
    display_name = current_user.email.split("@")[0].capitalize()
    created_date = current_user.created_at.strftime("%Y-%m-%d") if current_user.created_at else ""
    
    return {
        "id": current_user.id,
        "email": current_user.email,
        "display_name": display_name,
        "created_at": created_date
    }
