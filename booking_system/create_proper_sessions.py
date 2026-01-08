import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.db.models import TutoringSession, SessionType

def create_proper_sessions():
    print("📝 Creating proper Amanda Motaung tutoring sessions...")
    
    db = SessionLocal()
    
    # Clear existing sessions
    db.query(TutoringSession).delete()
    db.commit()
    
    tutor_name = "Amanda Motaung"
    tutor_rating = 4.9
    today = datetime.now()
    
    sessions_created = 0
    
    # GROUP SESSIONS - Next 2 Sundays
    print("\n📅 Creating Group Classes (Sundays):")
    for week_offset in range(2):
        days_until_sunday = (6 - today.weekday() + 7 * week_offset) % 7
        if days_until_sunday == 0 and week_offset == 0:
            days_until_sunday = 7
        
        session_date = today + timedelta(days=days_until_sunday)
        
        # Proper Sunday schedule
        sunday_schedule = [
            ("Mathematics", 10, "09:00", 2, 500),
            ("Mathematics", 11, "11:00", 2, 500),
            ("Mathematics", 12, "13:00", 2.5, 500),
            ("Physical Sciences", 10, "15:00", 2, 500),
            ("Physical Sciences", 11, "17:00", 2, 500),
            ("Physical Sciences", 12, "19:00", 2.5, 500),
        ]
        
        for subject, grade, time_str, duration, price in sunday_schedule:
            hour, minute = map(int, time_str.split(":"))
            start_time = session_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            end_time = start_time + timedelta(hours=duration)
            
            session = TutoringSession(
                subject=subject,
                grade=grade,
                session_type=SessionType.GROUP,
                start_time=start_time,
                end_time=end_time,
                max_students=10,
                current_students=0,
                price=price,
                tutor_name=tutor_name,
                tutor_id=1,
                tutor_rating=tutor_rating,
                day_of_week=0,  # SQLite: 0=Sunday
                is_active=True
            )
            
            db.add(session)
            sessions_created += 1
            print(f"  ✅ {subject} Grade {grade}: {session_date.strftime('%A %d %b')} {time_str}")
    
    # PRIVATE SESSIONS - Next 5 weekdays
    print("\n👤 Creating Private Sessions (Weekdays):")
    for day_offset in range(1, 8):  # Next 7 days
        session_date = today + timedelta(days=day_offset)
        day_num = session_date.weekday()
        
        # Skip weekends
        if day_num >= 5:
            continue
        
        # Time slots
        time_slots = [
            ("14:00", 1, 200),
            ("15:30", 1, 200),
            ("17:00", 1, 200),
        ]
        
        for time_str, duration, price in time_slots:
            hour, minute = map(int, time_str.split(":"))
            start_time = session_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            end_time = start_time + timedelta(hours=duration)
            
            # Create for both subjects and all grades
            for subject in ["Mathematics", "Physical Sciences"]:
                for grade in [10, 11, 12]:
                    session = TutoringSession(
                        subject=subject,
                        grade=grade,
                        session_type=SessionType.PRIVATE,
                        start_time=start_time,
                        end_time=end_time,
                        max_students=1,
                        current_students=0,
                        price=price,
                        tutor_name=tutor_name,
                        tutor_id=1,
                        tutor_rating=tutor_rating,
                        day_of_week=day_num + 1,  # Convert to SQLite format
                        is_active=True
                    )
                    
                    db.add(session)
                    sessions_created += 1
    
    try:
        db.commit()
        print(f"\n🎉 Created {sessions_created} proper sessions!")
        print(f"📊 Breakdown:")
        print(f"  • Group classes: 2 Sundays × 6 classes = 12")
        print(f"  • Private sessions: 5 weekdays × 3 time slots × 2 subjects × 3 grades = 90")
        print(f"  • Total: 102 sessions")
        
        # Show sample
        print(f"\n📅 Sample sessions:")
        sample_sessions = db.query(TutoringSession).order_by(TutoringSession.start_time).limit(5).all()
        for s in sample_sessions:
            print(f"  • {s.subject} Grade {s.grade} ({s.session_type}) - {s.start_time.strftime('%A %d %b %I:%M %p')}")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_proper_sessions()