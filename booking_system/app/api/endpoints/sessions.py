from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.db.database import get_db
from app.db.models import Session as SessionModel
from app.schemas.session import SessionResponse

router = APIRouter()

@router.get("/available", response_model=List[SessionResponse])
async def get_available_sessions(
    subject: Optional[str] = None,
    grade: Optional[str] = None,
    session_type: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """
    Get all available tutoring sessions with optional filters.
    """
    try:
        query = db.query(SessionModel).filter(
            SessionModel.is_active == True,
            SessionModel.is_bookable == True,
            SessionModel.start_time > datetime.now(),
            SessionModel.current_students < SessionModel.max_students
        )
        
        if subject:
            query = query.filter(SessionModel.subject == subject)
        if grade:
            query = query.filter(SessionModel.grade == grade)
        if session_type:
            query = query.filter(SessionModel.session_type == session_type)
        if date_from:
            query = query.filter(SessionModel.start_time >= date_from)
        if date_to:
            query = query.filter(SessionModel.start_time <= date_to)
        
        sessions = query.order_by(SessionModel.start_time).all()
        return sessions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: int, db: Session = Depends(get_db)):
    """
    Get a specific session by ID.
    """
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.get("/", response_model=List[SessionResponse])
async def get_all_sessions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all sessions (for admin use).
    """
    sessions = db.query(SessionModel).order_by(SessionModel.start_time).offset(skip).limit(limit).all()
    return sessions
