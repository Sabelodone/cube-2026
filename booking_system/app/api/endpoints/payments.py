"""
Payment endpoints for PayFast integration.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging

from app.database import get_db
from app.services.payment_service import payfast_service
from app.services.booking_service import update_booking_payment_status
from app.services.email_service import send_payment_confirmation

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/success")
async def payment_success(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Handle successful payment return.
    User is redirected here after successful payment.
    """
    params = dict(request.query_params)
    booking_id = params.get('m_payment_id')
    
    if not booking_id:
        raise HTTPException(status_code=400, detail="Missing booking ID")
    
    logger.info(f"Payment success for booking {booking_id}")
    
    # Return success page
    return {
        "status": "success",
        "message": "Payment completed successfully!",
        "booking_id": booking_id,
        "next_steps": [
            "You will receive a confirmation email shortly",
            "Check your booking status at /api/v1/bookings/{booking_id}",
            "Contact support if you have any questions"
        ]
    }

@router.get("/cancel")
async def payment_cancel(request: Request):
    """
    Handle cancelled payment.
    User is redirected here if they cancel the payment.
    """
    params = dict(request.query_params)
    booking_id = params.get('m_payment_id')
    
    logger.info(f"Payment cancelled for booking {booking_id}")
    
    return {
        "status": "cancelled",
        "message": "Payment was cancelled",
        "booking_id": booking_id,
        "note": "You can try again later or contact support"
    }

@router.post("/notify")
async def payment_notify(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    PayFast ITN (Instant Transaction Notification) endpoint.
    PayFast POSTs payment notifications here.
    """
    # Parse form data
    form_data = await request.form()
    notification_data = dict(form_data)
    
    logger.info(f"Received payment notification: {notification_data}")
    
    # Process the notification
    result = payfast_service.process_notification(notification_data)
    
    if result['status'] == 'error':
        logger.error(f"Payment notification error: {result['message']}")
        return {"status": "error", "message": result['message']}
    
    # Get booking ID
    booking_id = result.get('booking_id')
    payment_status = result.get('payment_status')
    
    if booking_id and payment_status:
        # Update booking in background
        background_tasks.add_task(
            process_payment_callback,
            db,
            booking_id,
            payment_status,
            result
        )
        
        # Return success to PayFast
        return {"status": "complete"}
    
    return {"status": "pending"}

async def process_payment_callback(
    db: Session,
    booking_id: str,
    payment_status: str,
    payment_data: Dict[str, Any]
):
    """
    Process payment callback in background.
    """
    try:
        # Map PayFast status to our system
        status_map = {
            'COMPLETE': 'PAID',
            'CANCELLED': 'CANCELLED',
            'FAILED': 'FAILED'
        }
        
        booking_status = status_map.get(payment_status, 'PENDING')
        
        # Update booking
        update_booking_payment_status(
            db=db,
            booking_id=int(booking_id),
            payment_status=booking_status,
            payment_reference=payment_data.get('pf_payment_id'),
            payment_data=payment_data
        )
        
        # Send confirmation email if paid
        if booking_status == 'PAID':
            send_payment_confirmation(booking_id=int(booking_id), payment_data=payment_data)
            
        logger.info(f"Processed payment callback for booking {booking_id}: {booking_status}")
        
    except Exception as e:
        logger.error(f"Error processing payment callback: {e}")

@router.post("/initiate/{booking_id}")
async def initiate_payment(
    booking_id: int,
    db: Session = Depends(get_db)
):
    """
    Initiate payment for a booking.
    Returns payment URL for redirect.
    """
    from app.services.booking_service import get_booking
    
    # Get booking details
    booking = get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Prepare booking data
    booking_data = {
        'id': booking.id,
        'student_name': booking.student_name,
        'student_email': booking.student_email,
        'student_phone': booking.student_phone,
        'amount': float(booking.amount),
        'session_type': booking.session.session_type,
        'subject': booking.session.subject,
        'grade': booking.session.grade
    }
    
    # Generate payment URL
    payment_url = payfast_service.create_payment_url(booking_data)
    
    return {
        "status": "success",
        "payment_url": payment_url,
        "booking_id": booking_id,
        "amount": booking.amount,
        "redirect_required": True
    }
