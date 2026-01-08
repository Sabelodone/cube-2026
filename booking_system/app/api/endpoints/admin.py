"""
Admin endpoints for system management.
Requires admin authentication (basic auth for now).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import secrets
import logging

from app.database import get_db
from app.db.models import Session as SessionModel, Booking
from app.schemas.session import SessionCreate, SessionUpdate
from app.schemas.booking import BookingUpdate
from app.services.session_service import create_session, update_session, delete_session
from app.services.booking_service import update_booking, cancel_booking, refund_booking

router = APIRouter()
security = HTTPBasic()
logger = logging.getLogger(__name__)

# Basic admin credentials (in production, use proper auth)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"  # Change this in production!

def verify_admin(credentials: HTTPBasicCredentials = Depends(security)):
    """Verify admin credentials."""
    correct_username = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)
    
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# Session Management
@router.post("/sessions/", status_code=201)
async def create_new_session(
    session_data: SessionCreate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Create a new session (admin only)."""
    logger.info(f"Admin {username} creating new session")
    return create_session(db, session_data)

@router.put("/sessions/{session_id}")
async def update_existing_session(
    session_id: int,
    session_update: SessionUpdate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Update an existing session (admin only)."""
    logger.info(f"Admin {username} updating session {session_id}")
    return update_session(db, session_id, session_update)

@router.delete("/sessions/{session_id}")
async def delete_existing_session(
    session_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Delete a session (admin only)."""
    logger.info(f"Admin {username} deleting session {session_id}")
    return delete_session(db, session_id)

@router.post("/sessions/{session_id}/disable")
async def disable_session(
    session_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Disable a session (admin only)."""
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session.is_bookable = False
    db.commit()
    db.refresh(session)
    
    logger.info(f"Admin {username} disabled session {session_id}")
    return {"message": "Session disabled", "session_id": session_id}

@router.post("/sessions/{session_id}/enable")
async def enable_session(
    session_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Enable a session (admin only)."""
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session.is_bookable = True
    db.commit()
    db.refresh(session)
    
    logger.info(f"Admin {username} enabled session {session_id}")
    return {"message": "Session enabled", "session_id": session_id}

# Booking Management
@router.get("/bookings/all")
async def get_all_bookings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Get all bookings with filters (admin only)."""
    query = db.query(Booking)
    
    # Apply filters
    if status:
        query = query.filter(Booking.booking_status == status)
    
    if start_date:
        try:
            start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            query = query.filter(Booking.created_at >= start)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start date format")
    
    if end_date:
        try:
            end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            query = query.filter(Booking.created_at <= end)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid end date format")
    
    total = query.count()
    bookings = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "bookings": bookings
    }

@router.put("/bookings/{booking_id}")
async def update_booking_admin(
    booking_id: int,
    booking_update: BookingUpdate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Update booking details (admin only)."""
    logger.info(f"Admin {username} updating booking {booking_id}")
    return update_booking(db, booking_id, booking_update)

@router.post("/bookings/{booking_id}/cancel")
async def cancel_booking_admin(
    booking_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Cancel a booking (admin only)."""
    logger.info(f"Admin {username} cancelling booking {booking_id}")
    return cancel_booking(db, booking_id, reason)

@router.post("/bookings/{booking_id}/refund")
async def refund_booking_admin(
    booking_id: int,
    refund_amount: Optional[float] = None,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Process refund for a booking (admin only)."""
    logger.info(f"Admin {username} processing refund for booking {booking_id}")
    return refund_booking(db, booking_id, refund_amount, reason)

# System Reports
@router.get("/reports/summary")
async def get_system_summary(
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Get system summary report (admin only)."""
    # Session statistics
    total_sessions = db.query(SessionModel).count()
    active_sessions = db.query(SessionModel).filter(
        SessionModel.is_active == True,
        SessionModel.is_bookable == True
    ).count()
    
    # Booking statistics
    total_bookings = db.query(Booking).count()
    confirmed_bookings = db.query(Booking).filter(
        Booking.booking_status == 'CONFIRMED'
    ).count()
    paid_bookings = db.query(Booking).filter(
        Booking.payment_status == 'COMPLETE'
    ).count()
    
    # Revenue statistics
    revenue_result = db.query(db.func.sum(Booking.amount)).filter(
        Booking.payment_status == 'COMPLETE'
    ).first()
    total_revenue = revenue_result[0] or 0
    
    # Upcoming sessions
    upcoming_sessions = db.query(SessionModel).filter(
        SessionModel.start_time > datetime.now(),
        SessionModel.is_active == True
    ).count()
    
    return {
        "summary": {
            "total_sessions": total_sessions,
            "active_sessions": active_sessions,
            "total_bookings": total_bookings,
            "confirmed_bookings": confirmed_bookings,
            "paid_bookings": paid_bookings,
            "total_revenue": float(total_revenue),
            "upcoming_sessions": upcoming_sessions
        },
        "timestamp": datetime.now().isoformat()
    }

@router.get("/reports/daily/{date}")
async def get_daily_report(
    date: str,
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Get daily report for specific date (admin only)."""
    try:
        report_date = datetime.fromisoformat(date)
        next_day = report_date + timedelta(days=1)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")
    
    # Bookings for the day
    daily_bookings = db.query(Booking).filter(
        Booking.created_at >= report_date,
        Booking.created_at < next_day
    ).all()
    
    # Sessions for the day
    daily_sessions = db.query(SessionModel).filter(
        SessionModel.start_time >= report_date,
        SessionModel.start_time < next_day
    ).all()
    
    # Calculate daily revenue
    daily_revenue_result = db.query(db.func.sum(Booking.amount)).filter(
        Booking.created_at >= report_date,
        Booking.created_at < next_day,
        Booking.payment_status == 'COMPLETE'
    ).first()
    daily_revenue = daily_revenue_result[0] or 0
    
    return {
        "date": date,
        "bookings_count": len(daily_bookings),
        "sessions_count": len(daily_sessions),
        "revenue": float(daily_revenue),
        "bookings": daily_bookings,
        "sessions": daily_sessions
    }

@router.get("/reports/popular")
async def get_popular_report(
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    username: str = Depends(verify_admin)
):
    """Get popular sessions report (admin only)."""
    cutoff_date = datetime.now() - timedelta(days=days)
    
    # Get popular sessions based on bookings
    popular_sessions = db.query(
        SessionModel.subject,
        SessionModel.grade,
        SessionModel.session_type,
        db.func.count(Booking.id).label('booking_count')
    ).join(
        Booking, SessionModel.id == Booking.session_id
    ).filter(
        Booking.created_at >= cutoff_date
    ).group_by(
        SessionModel.subject,
        SessionModel.grade,
        SessionModel.session_type
    ).order_by(
        db.func.count(Booking.id).desc()
    ).limit(limit).all()
    
    return {
        "period_days": days,
        "popular_sessions": [
            {
                "subject": session.subject,
                "grade": session.grade,
                "session_type": session.session_type,
                "booking_count": session.booking_count
            }
            for session in popular_sessions
        ]
    }
