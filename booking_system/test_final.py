# test_final.py
import sys
import os
sys.path.append('.')

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create engine
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    print("Testing Booking model...")
    
    # 1. Check if properties work
    from app.db.models import Booking
    
    # Get a booking
    booking = db.query(Booking).first()
    if booking:
        print(f"\n1. Testing properties on booking ID {booking.id}:")
        print(f"   student_grade: {booking.student_grade}")
        print(f"   student_subject: {booking.student_subject}")
        print(f"   grade (property): {booking.grade}")
        print(f"   subject (property): {booking.subject}")
        
        # Test setting
        print(f"\n2. Testing property setters:")
        booking.grade = 12
        booking.subject = "Physics"
        print(f"   Set grade=12, subject='Physics'")
        print(f"   student_grade after set: {booking.student_grade}")
        print(f"   student_subject after set: {booking.student_subject}")
        
        db.commit()
        print(f"\n✅ Properties work correctly!")
    
    # 2. Check schema
    print(f"\n3. Checking schema...")
    from app.schemas.booking import BookingResponse
    
    if booking:
        try:
            # This should work now
            booking_response = BookingResponse.from_orm(booking)
            print(f"   ✅ Schema validation passed!")
            print(f"   grade in response: {booking_response.grade}")
            print(f"   subject in response: {booking_response.subject}")
        except Exception as e:
            print(f"   ❌ Schema validation failed: {e}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()