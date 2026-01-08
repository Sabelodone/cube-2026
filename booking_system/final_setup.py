# direct_fix.py - Direct fix for PostgreSQL table creation
import os
import sys
from pathlib import Path
import time

print("="*70)
print("DIRECT POSTGRESQL FIX")
print("="*70)

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from app.db.database import engine
    print("✅ Database engine loaded")
    
    # Test connection first
    print("\nTesting PostgreSQL connection...")
    with engine.connect() as conn:
        result = conn.execute("SELECT version()")
        version = result.fetchone()[0]
        print(f"✅ Connected to: {version}")
        
        # Check current tables
        result = conn.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = [row[0] for row in result]
        print(f"\n📋 Current tables: {tables}")
        
        # Drop existing tables if they exist
        print("\nCleaning up existing tables...")
        for table in ['bookings', 'sessions']:
            try:
                conn.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
                print(f"  Dropped table: {table}")
            except Exception as e:
                print(f"  Could not drop {table}: {e}")
        
        conn.commit()
        
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)

# Now import models and create tables
print("\n" + "="*70)
print("CREATING TABLES")
print("="*70)

try:
    from app.db.database import Base
    from app.db.models import Session, Booking
    
    print("Creating tables with SQLAlchemy...")
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    with engine.connect() as conn:
        result = conn.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = [row[0] for row in result]
        
        if tables:
            print(f"\n✅ Successfully created {len(tables)} tables:")
            for table in tables:
                print(f"  - {table}")
                
            # Show table structure
            print("\n📋 Table structure:")
            for table in tables:
                result = conn.execute(f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = '{table}'
                    ORDER BY ordinal_position
                """)
                columns = [(row[0], row[1]) for row in result]
                print(f"\n  Table: {table}")
                for col_name, col_type in columns:
                    print(f"    {col_name}: {col_type}")
        else:
            print("❌ No tables were created!")
            
except Exception as e:
    print(f"❌ Error creating tables: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Create test data
print("\n" + "="*70)
print("CREATING TEST DATA")
print("="*70)

try:
    from datetime import datetime, timedelta
    from sqlalchemy.orm import Session as DBSession
    from app.db.database import SessionLocal
    from app.db.models import Session as SessionModel, Booking as BookingModel, BookingStatus
    
    db = SessionLocal()
    
    # Create sessions
    print("\nCreating tutoring sessions...")
    
    today = datetime.now()
    sessions = []
    
    # Group sessions (Sundays)
    days_until_sunday = (6 - today.weekday()) % 7
    next_sunday = today + timedelta(days=days_until_sunday)
    
    # Mathematics group sessions
    for hour in [9, 11, 14]:  # 9am, 11am, 2pm
        start_time = next_sunday.replace(hour=hour, minute=0, second=0, microsecond=0)
        session = SessionModel(
            subject="Mathematics",
            grade="10",
            session_type="group",
            tutor_name="Amanda Motaung",
            start_time=start_time,
            duration_minutes=60,
            end_time=start_time + timedelta(minutes=60),
            price=500.00,
            max_students=15,
            current_students=5,  # 5/15 spots taken
            is_active=True,
            is_bookable=True
        )
        sessions.append(session)
        print(f"  Created: Mathematics Grade 10 (Group) - {start_time.strftime('%A at %I:%M %p')}")
    
    # Physical Sciences group sessions
    for hour in [10, 13]:  # 10am, 1pm
        start_time = next_sunday.replace(hour=hour, minute=0, second=0, microsecond=0)
        session = SessionModel(
            subject="Physical Sciences",
            grade="11",
            session_type="group",
            tutor_name="Amanda Motaung",
            start_time=start_time,
            duration_minutes=60,
            end_time=start_time + timedelta(minutes=60),
            price=500.00,
            max_students=15,
            current_students=8,  # 8/15 spots taken
            is_active=True,
            is_bookable=True
        )
        sessions.append(session)
        print(f"  Created: Physical Sciences Grade 11 (Group) - {start_time.strftime('%A at %I:%M %p')}")
    
    # Private sessions (Weekdays)
    for day in range(1, 4):  # Next 3 weekdays
        for hour in [15, 16, 17]:  # 3pm, 4pm, 5pm
            start_time = today.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(days=day)
            
            # Skip weekends
            if start_time.weekday() >= 5:
                continue
                
            subject = "Mathematics" if hour % 2 == 0 else "Physical Sciences"
            session = SessionModel(
                subject=subject,
                grade="12",
                session_type="private",
                tutor_name="Amanda Motaung",
                start_time=start_time,
                duration_minutes=60,
                end_time=start_time + timedelta(minutes=60),
                price=200.00,
                max_students=1,
                current_students=0,  # Available
                is_active=True,
                is_bookable=True
            )
            sessions.append(session)
            print(f"  Created: {subject} Grade 12 (Private) - {start_time.strftime('%A at %I:%M %p')}")
    
    # Add all sessions to database
    db.add_all(sessions)
    db.commit()
    print(f"\n✅ Created {len(sessions)} tutoring sessions")
    
    # Create some bookings
    print("\nCreating sample bookings...")
    bookings = []
    
    # Book 3 sessions
    for i in range(3):
        if i < len(sessions):
            session = sessions[i]
            booking = BookingModel(
                session_id=session.id,
                student_name=f"Student {i+1}",
                student_email=f"student{i+1}@example.com",
                student_phone=f"+27123{i:06d}",
                amount=session.price,
                booking_status=BookingStatus.CONFIRMED,
                payment_status="COMPLETE",
                payment_reference=f"PAY{i:08d}",
                merchant_order_id=f"ORDER{i:08d}",
                created_at=datetime.now() - timedelta(days=i+1),
                paid_at=datetime.now() - timedelta(days=i+1)
            )
            bookings.append(booking)
            
            # Update session student count
            session.current_students += 1
    
    db.add_all(bookings)
    db.commit()
    print(f"✅ Created {len(bookings)} sample bookings")
    
    # Show summary
    print("\n" + "="*70)
    print("DATABASE SUMMARY")
    print("="*70)
    
    total_sessions = db.query(SessionModel).count()
    available_sessions = db.query(SessionModel).filter(
        SessionModel.is_active == True,
        SessionModel.is_bookable == True,
        SessionModel.start_time > datetime.now(),
        SessionModel.current_students < SessionModel.max_students
    ).count()
    
    total_bookings = db.query(BookingModel).count()
    
    print(f"\n📊 Statistics:")
    print(f"  Total sessions: {total_sessions}")
    print(f"  Available sessions: {available_sessions}")
    print(f"  Total bookings: {total_bookings}")
    
    print(f"\n📅 Sample upcoming sessions:")
    upcoming = db.query(SessionModel).filter(
        SessionModel.start_time > datetime.now()
    ).order_by(SessionModel.start_time).limit(3).all()
    
    for s in upcoming:
        print(f"\n  - {s.subject} Grade {s.grade} ({s.session_type})")
        print(f"    When: {s.start_time.strftime('%A, %d %B %Y at %I:%M %p')}")
        print(f"    Price: R{s.price:.2f}")
        print(f"    Spots left: {s.spots_left}")
        print(f"    Available: {'Yes' if s.is_available else 'No'}")
    
    db.close()
    
except Exception as e:
    print(f"❌ Error creating test data: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("SETUP COMPLETE!")
print("="*70)
print("\n🚀 To start the server:")
print("python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
print("\n📚 API Documentation will be at:")
print("http://localhost:8000/docs")
print("\n🔧 Test with:")
print("curl http://localhost:8000/")
print("curl http://localhost:8000/api/v1/sessions/available")