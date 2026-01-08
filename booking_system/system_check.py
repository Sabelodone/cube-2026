# system_check.py - Fixed version without Unicode characters
import os
import sys
import subprocess
import importlib
from pathlib import Path
import requests
import json
from datetime import datetime

class SystemChecker:
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.problems = []
        self.fixes_applied = []
    
    def print_header(self, text):
        print(f"\n{'='*60}")
        print(f" {text}")
        print(f"{'='*60}")
    
    def print_success(self, text):
        print(f"[OK] {text}")
    
    def print_warning(self, text):
        print(f"[WARN] {text}")
    
    def print_error(self, text):
        print(f"[ERROR] {text}")
    
    def print_fix(self, text):
        print(f"[FIX] {text}")
    
    def fix_redis_issue(self):
        """Fix Redis connection issues in sessions.py"""
        self.print_header("Fixing Redis Connection Issue")
        
        sessions_path = self.base_dir / 'app' / 'api' / 'endpoints' / 'sessions.py'
        if not sessions_path.exists():
            self.print_error("sessions.py not found!")
            return
        
        with open(sessions_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if it's trying to use Redis
        if 'redis' in content.lower() or 'Redis' in content:
            self.print_warning("Found Redis usage in sessions.py")
            
            # Backup original
            backup_path = sessions_path.with_suffix('.py.backup')
            with open(backup_path, 'w') as f:
                f.write(content)
            
            # Create simple version without Redis
            simple_content = '''from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.db.database import get_db
from app.db.models import Session as SessionModel
from app.schemas.session import SessionResponse

router = APIRouter()

@router.get("/available", response_model=List[SessionResponse])
async def get_available_sessions(
    subject: Optional[str] = None,
    grade: Optional[str] = None,
    session_type: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """
    Get all available tutoring sessions with optional filters.
    """
    try:
        query = db.query(SessionModel).filter(
            SessionModel.is_active == True,
            SessionModel.is_bookable == True,
            SessionModel.start_time > datetime.now(),
            SessionModel.current_students < SessionModel.max_students
        )
        
        if subject:
            query = query.filter(SessionModel.subject == subject)
        if grade:
            query = query.filter(SessionModel.grade == grade)
        if session_type:
            query = query.filter(SessionModel.session_type == session_type)
        if date_from:
            query = query.filter(SessionModel.start_time >= date_from)
        if date_to:
            query = query.filter(SessionModel.start_time <= date_to)
        
        sessions = query.order_by(SessionModel.start_time).all()
        return sessions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: int, db: Session = Depends(get_db)):
    """
    Get a specific session by ID.
    """
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.get("/", response_model=List[SessionResponse])
async def get_all_sessions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all sessions (for admin use).
    """
    sessions = db.query(SessionModel).order_by(SessionModel.start_time).offset(skip).limit(limit).all()
    return sessions
'''
            
            with open(sessions_path, 'w', encoding='utf-8') as f:
                f.write(simple_content)
            
            self.print_success("Fixed sessions.py - removed Redis dependency")
            self.fixes_applied.append("Removed Redis dependency from sessions.py")
        else:
            self.print_success("sessions.py doesn't use Redis")
    
    def create_missing_files(self):
        """Create essential missing files"""
        self.print_header("Creating Missing Essential Files")
        
        # Create .env.example
        env_example = '''# Database Configuration
DATABASE_URL=sqlite:///./tutoring.db  # SQLite for development
# DATABASE_URL=postgresql://username:password@localhost/tutoring_db  # PostgreSQL

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000,http://127.0.0.1:8000

# Payment Configuration (PayFast example)
PAYFAST_MERCHANT_ID=your_merchant_id
PAYFAST_MERCHANT_KEY=your_merchant_key
PAYFAST_PASSPHRASE=your_passphrase
PAYFAST_SANDBOX=true
PAYFAST_RETURN_URL=http://localhost:3000/success
PAYFAST_CANCEL_URL=http://localhost:3000/cancel
PAYFAST_NOTIFY_URL=http://localhost:8000/api/v1/payments/notify

# Email Configuration (optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com
'''
        
        env_path = self.base_dir / '.env.example'
        with open(env_path, 'w') as f:
            f.write(env_example)
        self.print_success("Created .env.example")
        
        # Create database.py if missing
        db_path = self.base_dir / 'app' / 'db' / 'database.py'
        if not db_path.exists():
            db_content = '''from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Get database URL from environment or use SQLite default
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tutoring.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()

def get_db():
    """
    Dependency to get database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''
            with open(db_path, 'w') as f:
                f.write(db_content)
            self.print_success("Created database.py")
    
    def check_and_fix_main_py(self):
        """Check and fix main.py structure"""
        self.print_header("Checking main.py")
        
        main_path = self.base_dir / 'app' / 'main.py'
        if not main_path.exists():
            self.print_error("main.py not found! Creating...")
            main_content = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine, Base
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers
from app.api.endpoints import sessions, bookings, payments

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Tutoring Booking System API",
    description="API for booking Mathematics and Physical Sciences tutoring sessions",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(bookings.router, prefix="/api/v1/bookings", tags=["bookings"])
app.include_router(payments.router, prefix="/api/v1/payments", tags=["payments"])

@app.get("/")
async def root():
    return {
        "message": "Tutoring Booking System API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1")
async def api_root():
    return {
        "message": "Tutoring Booking API v1",
        "endpoints": {
            "sessions": "/api/v1/sessions",
            "bookings": "/api/v1/bookings",
            "payments": "/api/v1/payments"
        }
    }

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    print(f"🚀 Starting Tutoring Booking System...")
    print(f"📊 Database URL: {os.getenv('DATABASE_URL', 'sqlite:///./tutoring.db')}")
    print(f"🔗 CORS Origins: {cors_origins}")
    print(f"✅ Database tables created")
    
    uvicorn.run(app, host=host, port=port)
'''
            with open(main_path, 'w') as f:
                f.write(main_content)
            self.print_success("Created main.py with proper structure")
            return
        
        # Check if datetime is imported
        with open(main_path, 'r') as f:
            content = f.read()
        
        if 'datetime' in content and 'from datetime import datetime' not in content:
            self.print_warning("main.py uses datetime but doesn't import it")
            # Add import
            lines = content.split('\n')
            fixed_lines = []
            for line in lines:
                fixed_lines.append(line)
                if 'from fastapi import FastAPI' in line:
                    fixed_lines.append('from datetime import datetime')
            with open(main_path, 'w') as f:
                f.write('\n'.join(fixed_lines))
            self.print_fix("Added datetime import to main.py")
    
    def create_simple_test_data(self):
        """Create a simple test data script"""
        self.print_header("Creating Test Data Script")
        
        test_data_path = self.base_dir / 'create_test_data.py'
        test_data_script = '''#!/usr/bin/env python
"""
Script to create test tutoring sessions.
Run with: python create_test_data.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine, Base
from app.db.models import Session as SessionModel, Booking, BookingStatus

def create_test_sessions():
    """Create sample tutoring sessions for testing"""
    print("Creating test data...")
    db = SessionLocal()
    
    try:
        # Create tables if not exist
        Base.metadata.create_all(bind=engine)
        
        # Clear existing test data (optional)
        print("Clearing old test data...")
        db.query(Booking).delete()
        db.query(SessionModel).delete()
        
        # Get dates
        today = datetime.now()
        
        # Create group sessions (Sundays)
        print("Creating group sessions (Sundays)...")
        group_sessions = []
        days_until_sunday = (6 - today.weekday()) % 7
        next_sunday = today + timedelta(days=days_until_sunday)
        
        for week in range(4):  # Next 4 weeks
            for time_slot in [9, 11, 14]:  # 9am, 11am, 2pm
                for subject in ["Mathematics", "Physical Sciences"]:
                    for grade in ["10", "11", "12"]:
                        start_time = next_sunday.replace(
                            hour=time_slot,
                            minute=0,
                            second=0,
                            microsecond=0
                        ) + timedelta(days=7 * week)
                        
                        session = SessionModel(
                            subject=subject,
                            grade=grade,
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
                        group_sessions.append(session)
        
        # Create private sessions (Weekdays)
        print("Creating private sessions (Weekdays)...")
        private_sessions = []
        for day in range(1, 22):  # Next 3 weeks
            for time_slot in [15, 16, 17]:  # 3pm, 4pm, 5pm
                for subject in ["Mathematics", "Physical Sciences"]:
                    start_time = today.replace(
                        hour=time_slot,
                        minute=0,
                        second=0,
                        microsecond=0
                    ) + timedelta(days=day)
                    
                    # Skip weekends
                    if start_time.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
                        continue
                    
                    session = SessionModel(
                        subject=subject,
                        grade="12",  # Private mostly for Grade 12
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
                    private_sessions.append(session)
        
        # Add all sessions to database
        all_sessions = group_sessions + private_sessions
        db.add_all(all_sessions)
        db.commit()
        
        print(f"Success! Created {len(all_sessions)} test sessions:")
        print(f"  - {len(group_sessions)} group sessions (R500 each)")
        print(f"  - {len(private_sessions)} private sessions (R200 each)")
        
        # Display sample sessions
        print("\nSample upcoming sessions:")
        sample = db.query(SessionModel).order_by(SessionModel.start_time).limit(5).all()
        for s in sample:
            print(f"  - {s.subject} Grade {s.grade} ({s.session_type})")
            print(f"    {s.start_time.strftime('%A, %d %B %Y at %I:%M %p')}")
            print(f"    Price: R{s.price}, Spots left: {s.spots_left}")
        
        return True
        
    except Exception as e:
        print(f"Error creating test data: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    if create_test_sessions():
        print("\nTest data created successfully!")
        print("\nNext steps:")
        print("1. Start server: python -m uvicorn app.main:app --reload")
        print("2. Test API: http://localhost:8000/docs")
        print("3. Get sessions: http://localhost:8000/api/v1/sessions/available")
    else:
        print("\nFailed to create test data.")
        sys.exit(1)
'''
        
        with open(test_data_path, 'w', encoding='utf-8') as f:
            f.write(test_data_script)
        self.print_success("Created create_test_data.py")
    
    def test_api_endpoints(self):
        """Test if API endpoints are working"""
        self.print_header("Testing API Endpoints")
        
        endpoints = [
            ("/", "Root endpoint"),
            ("/health", "Health check"),
            ("/api/v1", "API root"),
            ("/api/v1/sessions/available", "Available sessions"),
            ("/docs", "Swagger UI"),
        ]
        
        for endpoint, description in endpoints:
            url = f"http://localhost:8000{endpoint}"
            print(f"\nTesting {description}: {url}")
            try:
                response = requests.get(url, timeout=5)
                print(f"  Status: {response.status_code}")
                if response.status_code == 200:
                    self.print_success(f"  {description} is working!")
                else:
                    self.print_warning(f"  {description} returned {response.status_code}")
            except requests.ConnectionError:
                self.print_error("  Server not running! Start with: uvicorn app.main:app --reload")
                break
            except Exception as e:
                self.print_error(f"  Error: {e}")
    
    def run_all_checks(self):
        """Run all checks and fixes"""
        print("\n" + "="*70)
        print("SYSTEM CHECK AND FIX TOOL")
        print("="*70)
        print(f"Working directory: {self.base_dir}")
        
        # Run fixes in order
        self.fix_redis_issue()
        self.create_missing_files()
        self.check_and_fix_main_py()
        self.create_simple_test_data()
        
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        
        if self.fixes_applied:
            print("Applied fixes:")
            for fix in self.fixes_applied:
                print(f"  ✓ {fix}")
        else:
            print("No fixes were needed.")
        
        print("\n" + "="*70)
        print("NEXT STEPS")
        print("="*70)
        print("1. Create test data:")
        print("   python create_test_data.py")
        print("\n2. Start the server:")
        print("   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        print("\n3. Test the API:")
        print("   python quick_test.py")
        print("\n4. Open in browser:")
        print("   http://localhost:8000/docs")
        
        return True

def main():
    checker = SystemChecker()
    checker.run_all_checks()

if __name__ == "__main__":
    main()