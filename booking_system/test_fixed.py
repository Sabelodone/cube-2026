# test_new_booking.py
import sys
sys.path.append('.')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.models import Booking, Session
from app.schemas.booking import BookingCreate
from datetime import datetime, timedelta

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    print("Testing new booking creation with grade/subject...")
    
    # 1. First, get or create a test session
    session = db.query(Session).first()
    if not session:
        print("No sessions found, creating a test session...")
        session = Session(
            subject="Mathematics",
            grade="12",
            start_time=datetime.now() + timedelta(days=1),
            tutor_name="Test Tutor",
            price=200.0,
            session_type="private",
            max_students=10,
            current_students=0,
            is_active=True
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        print(f"Created test session ID: {session.id}")
    
    print(f"\n1. Using session ID: {session.id}")
    print(f"   Subject: {session.subject}, Grade: {session.grade}")
    
    # 2. Create a booking with grade and subject
    from app.services.booking_service import BookingService
    booking_service = BookingService(db)
    
    booking_data = BookingCreate(
        session_id=session.id,
        student_name="Test Student",
        student_email="test@example.com",
        student_phone="+27112223333",
        grade=11,  # User's chosen grade (different from session)
        subject="Physical Sciences"  # User's chosen subject (different from session)
    )
    
    print(f"\n2. Creating booking with:")
    print(f"   Student's chosen grade: {booking_data.grade}")
    print(f"   Student's chosen subject: {booking_data.subject}")
    
    try:
        booking = booking_service.create_booking(session.id, booking_data)
        print(f"\n✅ Booking created successfully!")
        print(f"   Booking ID: {booking.id}")
        print(f"   Database student_grade: {booking.student_grade}")
        print(f"   Database student_subject: {booking.student_subject}")
        print(f"   Property grade: {booking.grade}")
        print(f"   Property subject: {booking.subject}")
        
        # 3. Test schema validation
        print(f"\n3. Testing schema response...")
        from app.schemas.booking import BookingResponse
        
        # Create response using model_validate (new Pydantic V2 way)
        response = BookingResponse.model_validate(booking)
        print(f"   Response grade: {response.grade}")
        print(f"   Response subject: {response.subject}")
        
        # Check if values match
        if response.grade == booking_data.grade and response.subject == booking_data.subject:
            print(f"   ✅ Values match! Everything works!")
        else:
            print(f"   ❌ Values don't match!")
            print(f"     Expected: grade={booking_data.grade}, subject={booking_data.subject}")
            print(f"     Got: grade={response.grade}, subject={response.subject}")
        
    except Exception as e:
        print(f"\n❌ Error creating booking: {e}")
        import traceback
        traceback.print_exc()
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()