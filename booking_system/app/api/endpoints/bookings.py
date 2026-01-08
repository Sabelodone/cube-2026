# app/api/endpoints/bookings.py
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.db.database import get_db
from app.db.models import Booking
from app.schemas.booking import BookingCreate, BookingResponse, PaymentRequest, PaymentResponse
from app.services.booking_service import BookingService
from app.services.cache_service import cache_service

router = APIRouter(prefix="/bookings", tags=["bookings"])

@router.post("/", response_model=BookingResponse)
async def create_booking(
    booking_data: BookingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a new booking with thread-safe locking"""
    booking_service = BookingService(db)
    
    # Check rate limit
    rate_key = f"ratelimit:booking:{booking_data.student_email}"
    allowed, remaining = cache_service.check_rate_limit(rate_key, 5, 60)
    
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Too many booking attempts. Try again in {remaining} seconds.",
            headers={"Retry-After": "60"}
        )
    
    # Create booking
    success, booking, message = booking_service.create_booking(
        booking_data.session_id,
        booking_data
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    # Schedule async tasks
    background_tasks.add_task(
        booking_service.process_booking_queue,
        booking.session_id
    )
    
    return booking

@router.post("/bulk/{session_id}")
async def bulk_create_bookings(
    session_id: int,
    booking_requests: List[BookingCreate],
    db: Session = Depends(get_db)
):
    """Bulk create bookings for a session"""
    booking_service = BookingService(db)
    
    results = booking_service.bulk_book_session(session_id, booking_requests)
    
    return {
        "session_id": session_id,
        "total_requests": len(booking_requests),
        "results": [
            {
                "student_email": booking_requests[i].student_email,
                "success": success,
                "message": message
            }
            for i, (success, message) in enumerate(results)
        ]
    }

@router.get("/queue/{session_id}/position")
async def get_queue_position(
    session_id: int,
    user_email: str = Query(..., description="User email to check position"),
    db: Session = Depends(get_db)
):
    """Check position in booking queue"""
    position = cache_service.get_queue_position(session_id, user_email)
    
    if position:
        return {
            "session_id": session_id,
            "user_email": user_email,
            "position": position,
            "estimated_wait": position * 30  # 30 seconds per position
        }
    else:
        raise HTTPException(
            status_code=404,
            detail="Not in queue for this session"
        )

@router.post("/confirm/{booking_id}")
async def confirm_booking(
    booking_id: int,
    payment_data: dict,
    db: Session = Depends(get_db)
):
    """Confirm booking after payment"""
    booking_service = BookingService(db)
    
    booking = booking_service.confirm_booking(booking_id, payment_data)
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return booking

@router.post("/cancel/{booking_id}")
async def cancel_booking(
    booking_id: int,
    user_email: str = Query(None, description="User email for verification"),
    db: Session = Depends(get_db)
):
    """Cancel a booking"""
    booking_service = BookingService(db)
    
    success = booking_service.cancel_booking(booking_id, user_email)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Unable to cancel booking"
        )
    
    return {"success": True, "message": "Booking cancelled"}

@router.get("/stats")
async def get_booking_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get booking statistics"""
    booking_service = BookingService(db)
    return booking_service.get_booking_stats(days)

@router.get("/health")
async def get_system_health(db: Session = Depends(get_db)):
    """Get system health status"""
    booking_service = BookingService(db)
    return booking_service.get_system_health()

@router.get("/popular")
async def get_popular_sessions(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get popular sessions"""
    booking_service = BookingService(db)
    return booking_service.get_popular_sessions(limit)

@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific booking"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return booking