#!/usr/bin/env python
"""
Simple test data creation script.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine, Base
from app.db.models import Session as SessionModel

def create_test_sessions():
    print("Creating test data...")
    db = SessionLocal()
    
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        # Clear existing data
        db.query(SessionModel).delete()
        db.commit()
        
        # Create some test sessions
        sessions = []
        
        # Today's date
        today = datetime.now()
        
        # Create 5 group sessions
        for i in range(5):
            start_time = today.replace(hour=9+i, minute=0, second=0) + timedelta(days=i*7)
            session = SessionModel(
                subject="Mathematics",
                grade="10",
                session_type="group",
                tutor_name="Amanda Motaung",
                start_time=start_time,
                end_time=start_time + timedelta(minutes=60),
                duration_minutes=60,
                price=500.00,
                max_students=15,
                current_students=0,
                is_active=True,
                is_bookable=True
            )
            sessions.append(session)
        
        # Create 5 private sessions
        for i in range(5):
            start_time = today.replace(hour=14+i, minute=0, second=0) + timedelta(days=i+1)
            session = SessionModel(
                subject="Physical Sciences",
                grade="12",
                session_type="private",
                tutor_name="Amanda Motaung",
                start_time=start_time,
                end_time=start_time + timedelta(minutes=60),
                duration_minutes=60,
                price=200.00,
                max_students=1,
                current_students=0,
                is_active=True,
                is_bookable=True
            )
            sessions.append(session)
        
        db.add_all(sessions)
        db.commit()
        
        print(f"Created {len(sessions)} test sessions")
        
        # Show what was created
        all_sessions = db.query(SessionModel).all()
        print(f"Total sessions in database: {len(all_sessions)}")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    if create_test_sessions():
        print("\nTest data created successfully!")
        print("\nYou can now start the server:")
        print("  python -m uvicorn app.main:app --reload")
    else:
        print("\nFailed to create test data.")
        sys.exit(1)
