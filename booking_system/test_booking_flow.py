import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.db.models import TutoringSession, SessionType

def create_sessions():
    print("📝 Creating Amanda Motaung's tutoring sessions...")
    
    db = SessionLocal()
    
    tutor_name = "Amanda Motaung"
    tutor_rating = 4.9
    today = datetime.now()
    
    # Create a few test sessions
    test_sessions = [
        {
            "subject": "Mathematics",
            "grade": 12,
            "session_type": SessionType.GROUP,
            "start_time": today + timedelta(days=7, hours=9),  # Next Sunday 9 AM
            "end_time": today + timedelta(days=7, hours=11),
            "max_students": 10,
            "price": 500,
            "day_of_week": 0  # SQLite: 0=Sunday
        },
        {
            "subject": "Physical Sciences",
            "grade": 11,
            "session_type": SessionType.GROUP,
            "start_time": today + timedelta(days=7, hours=11),
            "end_time": today + timedelta(days=7, hours=13),
            "max_students": 10,
            "price": 500,
            "day_of_week": 0  # SQLite: 0=Sunday
        },
        {
            "subject": "Mathematics",
            "grade": 10,
            "session_type": SessionType.PRIVATE,
            "start_time": today + timedelta(days=1, hours=14),  # Tomorrow 2 PM
            "end_time": today + timedelta(days=1, hours=15),
            "max_students": 1,
            "price": 200,
            "day_of_week": (today + timedelta(days=1)).weekday() + 1  # Convert to SQLite format
        }
    ]
    
    for session_data in test_sessions:
        session = TutoringSession(
            **session_data,
            tutor_name=tutor_name,
            tutor_id=1,
            tutor_rating=tutor_rating,
            current_students=0,
            is_active=True
        )
        db.add(session)
    
    try:
        db.commit()
        print("✅ Created 3 test sessions:")
        print("  1. Mathematics Grade 12 (Group) - Next Sunday 9:00 AM")
        print("  2. Physical Sciences Grade 11 (Group) - Next Sunday 11:00 AM")
        print("  3. Mathematics Grade 10 (Private) - Tomorrow 2:00 PM")
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_sessions()