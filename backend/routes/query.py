from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
from models import User
from services.agent_service import query_agent

router = APIRouter(prefix="/api/v1", tags=["ai"])

class QueryRequest(BaseModel):
    question: str
    session_id: str

class QueryResponse(BaseModel):
    question: str
    session_id: str
    answer: str

@router.post("/query", response_model=QueryResponse)
def handle_ai_query(
    request: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    scoped_session_id = f"user_{current_user.id}:{request.session_id}"

    answer_text = query_agent(
        question=request.question,
        session_id=scoped_session_id,
        user_id=current_user.id,
        db=db
    )

    return QueryResponse(
        question=request.question,
        session_id=request.session_id,
        answer=answer_text
    )
