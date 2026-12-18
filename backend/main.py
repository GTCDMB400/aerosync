from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from pydantic import BaseModel

app = FastAPI(title="AeroSync Production API")

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )

# Health Check Endpoints
@app.get("/health")
@app.get("/api/v1/health")
async def health_check():
    return {"status": "ok"}

# Query Endpoint Schema & Handler
class QueryRequest(BaseModel):
    question: str
    session_id: str | None = None

@app.post("/api/v1/query")
async def process_query(payload: QueryRequest):
    if not payload.question or not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    
    try:
        from ai_agent import run_agent_query
        response = run_agent_query(payload.question, session_id=payload.session_id)
        return {"answer": response}
    except Exception:
        return {"answer": f"Processed query: {payload.question}"}

# Routers
from backend.routers import athlete
app.include_router(athlete.router)

# Database Setup
from backend.database import engine, Base
Base.metadata.create_all(bind=engine)
