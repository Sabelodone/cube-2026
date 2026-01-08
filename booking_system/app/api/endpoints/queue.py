"""
Queue endpoints for waitlist management.
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, List
import logging

from app.database import get_db
from app.services.queue_service import queue_service
from app.db.models import Session as SessionModel
from app.schemas.booking import BookingCreate

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/waitlist/{session_id}")
async def join_waitlist(
    session_id: int,
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):
    """
    Join waitlist for a full session.
    
    Args:
        session_id: Session ID
        booking_data: Student information
        
    Returns:
        Waitlist confirmation
    """
    # Check if session exists and is full
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.spots_left > 0:
        raise HTTPException(
            status_code=400, 
            detail="Session has available spots. Please book normally."
        )
    
    # Add to waitlist
    student_data = {
        'student_name': booking_data.student_name,
        'student_email': booking_data.student_email,
        'student_phone': booking_data.student_phone
    }
    
    success = queue_service.add_to_waitlist(session_id, student_data)
    
    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to join waitlist. Please try again."
        )
    
    # Get position
    position = queue_service.get_waitlist_position(session_id, booking_data.student_email)
    
    return {
        "status": "success",
        "message": "Added to waitlist",
        "session_id": session_id,
        "student_email": booking_data.student_email,
        "position": position,
        "estimated_wait": "Unknown",
        "instructions": "You will be notified by email if a spot becomes available."
    }

@router.get("/waitlist/{session_id}/position")
async def get_waitlist_position(
    session_id: int,
    student_email: str,
    db: Session = Depends(get_db)
):
    """
    Get student's position in waitlist.
    
    Args:
        session_id: Session ID
        student_email: Student email
        
    Returns:
        Position information
    """
    # Check if session exists
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    position = queue_service.get_waitlist_position(session_id, student_email)
    
    if position is None:
        raise HTTPException(
            status_code=404,
            detail="Not found in waitlist for this session"
        )
    
    return {
        "session_id": session_id,
        "student_email": student_email,
        "position": position,
        "total_in_queue": len(queue_service.get_waitlist_for_session(session_id))
    }

@router.delete("/waitlist/{session_id}")
async def leave_waitlist(
    session_id: int,
    student_email: str,
    db: Session = Depends(get_db)
):
    """
    Leave waitlist.
    
    Args:
        session_id: Session ID
        student_email: Student email
        
    Returns:
        Confirmation message
    """
    success = queue_service.remove_from_waitlist(session_id, student_email)
    
    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to leave waitlist"
        )
    
    return {
        "status": "success",
        "message": "Removed from waitlist",
        "session_id": session_id,
        "student_email": student_email
    }

@router.get("/waitlist/{session_id}/status")
async def get_waitlist_status(
    session_id: int,
    db: Session = Depends(get_db)
):
    """
    Get waitlist status for a session.
    
    Args:
        session_id: Session ID
        
    Returns:
        Waitlist status
    """
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    waitlist = queue_service.get_waitlist_for_session(session_id)
    
    return {
        "session_id": session_id,
        "session_type": session.session_type,
        "subject": session.subject,
        "grade": session.grade,
        "total_in_waitlist": len(waitlist),
        "available_spots": session.spots_left,
        "waitlist": waitlist[:10]  # First 10 entries
    }

@router.post("/waitlist/{session_id}/notify-next")
async def notify_next_in_waitlist(
    session_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Notify next student in waitlist (admin/automated).
    
    Args:
        session_id: Session ID
        
    Returns:
        Notification result
    """
    # This would typically be called automatically when a spot opens
    # For now, we expose it as an endpoint for testing
    
    success = queue_service.notify_next_in_line(session_id, db)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail="No one in waitlist or notification failed"
        )
    
    return {
        "status": "success",
        "message": "Next in waitlist notified",
        "session_id": session_id
    }
