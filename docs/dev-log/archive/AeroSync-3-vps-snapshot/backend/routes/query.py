"""
AeroSync AI — API Route Handlers with Full OpenAPI Documentation
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
import sys
import os

# Ensure project root (/opt/aerosync) is in sys.path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

try:
    from backend.services.agent_service import execute_user_query
except ImportError:
    from services.agent_service import execute_user_query

router = APIRouter(prefix="/api/v1", tags=["Athlete Intelligence"])

class QueryRequest(BaseModel):
    question: str = Field(
        ..., 
        description="The athlete's question or command.",
        examples=["How is my training load looking this month?"]
    )
    session_id: str = Field(
        default="default_session",
        description="Unique conversation session identifier for contextual memory.",
        examples=["session_user_123"]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "question": "What is my peak cycling power and how has my load changed?",
                    "session_id": "athlete_session_001"
                }
            ]
        }
    }

class QueryResponse(BaseModel):
    question: str
    session_id: str
    answer: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "question": "What is my peak cycling power and how has my load changed?",
                    "session_id": "athlete_session_001",
                    "answer": "Your peak power activity was 'Morning Ride' reaching 206.3 W. Overall training time is up 18%."
                }
            ]
        }
    }

@router.post(
    "/query", 
    response_model=QueryResponse, 
    status_code=status.HTTP_200_OK,
    summary="Execute Athlete Intelligence Query",
    description="Processes natural language athletic prompts using deterministic SQL tools and Gemini context memory."
)
async def query_agent(payload: QueryRequest):
    if not payload.question or not payload.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Question string cannot be empty."
        )
        
    try:
        answer = execute_user_query(payload.question, session_id=payload.session_id)
        return QueryResponse(
            question=payload.question,
            session_id=payload.session_id,
            answer=answer
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Internal agent server error: {str(e)}"
        )
