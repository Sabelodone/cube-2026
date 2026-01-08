# create_sample_sessions.py
import sys
import os
from datetime import datetime, timedelta

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.db.models import Session as SessionModel

def create_sample_sessions():
    """Create real sessions in the database"""
    db = SessionLocal()
    
    try:
        # Check if sessions already exist
        existing = db.query(SessionModel).count()
        if existing > 0:
            print(f"✅ Database already has {existing} sessions")
            return
        
        # Create sample sessions
        sessions = []
        
        # Today's date
        today = datetime.now()
        
        # Create 6 sample sessions
        sample_data = [
            # Mathematics sessions
            {
                "subject": "Mathematics",
                "grade": "10",
                "session_type": "group",
                "start_time": today + timedelta(days=1, hours=10),  # Tomorrow 10am
                "tutor_name": "Dr. James Wilson",
                "price": 500.00,
                "max_students": 15,
                "current_students": 8,
                "is_active": True
            },
            {
                "subject": "Mathematics",
                "grade": "11",
                "session_type": "private",
                "start_time": today + timedelta(days=2, hours=14),  # Day after tomorrow 2pm
                "tutor_name": "Prof. Sarah Chen",
                "price": 200.00,
                "max_students": 1,
                "current_students": 0,
                "is_active": True
            },
            {
                "subject": "Mathematics",
                "grade": "12",
                "session_type": "group",
                "start_time": today + timedelta(days=3, hours=16),  # 3 days from now 4pm
                "tutor_name": "Mr. David Johnson",
                "price": 550.00,
                "max_students": 12,
                "current_students": 5,
                "is_active": True
            },
            # Physical Sciences sessions
            {
                "subject": "Physical Sciences",
                "grade": "10",
                "session_type": "group",
                "start_time": today + timedelta(days=1, hours=13),  # Tomorrow 1pm
                "tutor_name": "Dr. Michael Brown",
                "price": 500.00,
                "max_students": 15,
                "current_students": 6,
                "is_active": True
            },
            {
                "subject": "Physical Sciences",
                "grade": "11",
                "session_type": "private",
                "start_time": today + timedelta(days=2, hours=11),  # Day after tomorrow 11am
                "tutor_name": "Ms. Emily Davis",
                "price": 200.00,
                "max_students": 1,
                "current_students": 0,
                "is_active": True
            },
            {
                "subject": "Physical Sciences",
                "grade": "12",
                "session_type": "group",
                "start_time": today + timedelta(days=3, hours=9),  # 3 days from now 9am
                "tutor_name": "Prof. Robert Taylor",
                "price": 550.00,
                "max_students": 12,
                "current_students": 9,
                "is_active": True
            }
        ]
        
        for i, data in enumerate(sample_data, 1):
            session = SessionModel(**data)
            db.add(session)
            sessions.append(session)
        
        db.commit()
        
        print(f"✅ Created {len(sessions)} real sessions in database")
        print("📋 Session details:")
        for session in sessions:
            print(f"   - {session.subject} Grade {session.grade} with {session.tutor_name} at {session.start_time}")
        
    except Exception as e:
        print(f"❌ Error creating sessions: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_sessions()