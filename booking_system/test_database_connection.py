# test_database_connection.py
from app.db.session import SessionLocal
from app.db.models import Session, Booking

db = SessionLocal()

try:
    # Count sessions
    session_count = db.query(Session).count()
    print(f"✅ Database connected!")
    print(f"📊 Sessions in database: {session_count}")
    
    # Count bookings
    booking_count = db.query(Booking).count()
    print(f"📊 Bookings in database: {booking_count}")
    
    # List recent bookings
    recent_bookings = db.query(Booking).order_by(Booking.created_at.desc()).limit(5).all()
    print("\n📋 Recent bookings:")
    for booking in recent_bookings:
        print(f"  - ID: {booking.id}, Student: {booking.student_name}, Status: {booking.booking_status}")
    
except Exception as e:
    print(f"❌ Database error: {e}")
finally:
    db.close()