# test_payment_callback.py
import sys
sys.path.append('.')

from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.models import Booking

client = TestClient(app)
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

print("=" * 50)
print("PAYMENT CALLBACK TEST")
print("=" * 50)

try:
    # Get a PENDING booking
    booking = db.query(Booking).filter(
        Booking.booking_status == "PENDING"
    ).first()
    
    if not booking:
        print("No PENDING bookings found. Creating one...")
        # Create a test booking
        from app.services.booking_service import BookingService
        from app.schemas.booking import BookingCreate
        from app.db.models import Session
        from datetime import datetime, timedelta
        
        session = db.query(Session).first()
        if not session:
            print("No sessions found. Cannot test.")
            sys.exit(1)
        
        booking_service = BookingService(db)
        booking_data = BookingCreate(
            session_id=session.id,
            student_name="Callback Test",
            student_email="callback@test.com",
            student_phone="+27111111111",
            grade=12,
            subject="Mathematics"
        )
        
        booking = booking_service.create_booking(session.id, booking_data)
        print(f"Created test booking ID: {booking.id}")
    
    print(f"\n1. Testing with booking ID: {booking.id}")
    print(f"   Current status: {booking.booking_status}")
    print(f"   Payment status: {booking.payment_status}")
    
    # Simulate PayFast callback data
    print(f"\n2. Simulating PayFast callback...")
    
    callback_data = {
        "m_payment_id": str(booking.id),
        "pf_payment_id": "1234567890",
        "payment_status": "COMPLETE",
        "item_name": f"Tutoring Session - Booking {booking.id}",
        "amount_gross": str(booking.amount),
        "amount_fee": "10.00",
        "amount_net": str(booking.amount - 10.0),
        "merchant_order_id": str(booking.id)
    }
    
    print(f"   Callback data: {callback_data}")
    
    # Test the callback endpoint
    print(f"\n3. Testing callback endpoint...")
    try:
        response = client.post(
            f"/api/v1/bookings/{booking.id}/payment/callback",
            data=callback_data
        )
        
        print(f"   Response status: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        # Refresh booking from DB
        db.refresh(booking)
        print(f"\n4. Booking after callback:")
        print(f"   Booking status: {booking.booking_status}")
        print(f"   Payment status: {booking.payment_status}")
        print(f"   Paid at: {booking.paid_at}")
        print(f"   Payment reference: {booking.payment_reference}")
        
    except Exception as e:
        print(f"   ❌ Callback test failed: {e}")
        import traceback
        traceback.print_exc()
    
finally:
    db.close()

print(f"\n" + "=" * 50)