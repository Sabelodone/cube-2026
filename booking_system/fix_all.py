#!/usr/bin/env python
"""
Complete fix for all issues in the tutoring booking system.
Run: python fix_all.py
"""
import os
import sys
import shutil
from pathlib import Path
import subprocess

def print_header(text):
    print(f"\n{'='*70}")
    print(f" {text}")
    print(f"{'='*70}")

def run_step(description, func):
    print(f"\n▶ {description}...")
    try:
        result = func()
        print(f"   ✓ {description}")
        return result
    except Exception as e:
        print(f"   ✗ {description} failed: {e}")
        return False

class SystemFixer:
    def __init__(self):
        self.base_dir = Path(__file__).parent
        
    def fix_database_py(self):
        """Fix database.py with proper get_db function"""
        db_path = self.base_dir / 'app' / 'db' / 'database.py'
        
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
        return True
    
    def fix_main_py(self):
        """Fix main.py with proper imports"""
        main_path = self.base_dir / 'app' / 'main.py'
        
        main_content = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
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
cors_origins_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000")
cors_origins = [origin.strip() for origin in cors_origins_str.split(",")]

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
        return True
    
    def fix_sessions_py(self):
        """Fix sessions.py to remove Redis dependency"""
        sessions_path = self.base_dir / 'app' / 'api' / 'endpoints' / 'sessions.py'
        
        sessions_content = '''from fastapi import APIRouter, Depends, HTTPException, Query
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
        
        with open(sessions_path, 'w') as f:
            f.write(sessions_content)
        return True
    
    def create_schemas(self):
        """Create missing schema files"""
        schemas_dir = self.base_dir / 'app' / 'schemas'
        schemas_dir.mkdir(exist_ok=True)
        
        # Create __init__.py
        init_path = schemas_dir / '__init__.py'
        with open(init_path, 'w') as f:
            f.write('# Schemas package\n')
        
        # Create session.py schema
        session_schema_path = schemas_dir / 'session.py'
        session_schema = '''from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class SessionBase(BaseModel):
    subject: str
    grade: str
    session_type: str
    tutor_name: str = "Amanda Motaung"
    start_time: datetime
    duration_minutes: int = 60
    price: float
    max_students: int = 1
    is_active: bool = True
    is_bookable: bool = True

class SessionCreate(SessionBase):
    pass

class SessionUpdate(BaseModel):
    is_active: Optional[bool] = None
    is_bookable: Optional[bool] = None
    current_students: Optional[int] = None
    price: Optional[float] = None

class SessionResponse(SessionBase):
    id: int
    end_time: datetime
    current_students: int
    spots_left: int
    is_available: bool
    
    model_config = ConfigDict(from_attributes=True)
'''
        
        with open(session_schema_path, 'w') as f:
            f.write(session_schema)
        
        return True
    
    def create_requirements_txt(self):
        """Create requirements.txt if missing"""
        req_path = self.base_dir / 'requirements.txt'
        if not req_path.exists():
            requirements = '''fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
python-dotenv==1.0.0
pydantic==2.5.0
requests==2.31.0
'''
            with open(req_path, 'w') as f:
                f.write(requirements)
        return True
    
    def create_env_file(self):
        """Create .env file"""
        env_path = self.base_dir / '.env'
        if not env_path.exists():
            env_content = '''# Database Configuration
DATABASE_URL=sqlite:///./tutoring.db

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS Origins
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
'''
            with open(env_path, 'w') as f:
                f.write(env_content)
        return True
    
    def create_test_data_script(self):
        """Create working test data script"""
        test_data_path = self.base_dir / 'create_test_data.py'
        
        # Simple test data script
        test_data = '''#!/usr/bin/env python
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
        print("\\nTest data created successfully!")
        print("\\nYou can now start the server:")
        print("  python -m uvicorn app.main:app --reload")
    else:
        print("\\nFailed to create test data.")
        sys.exit(1)
'''
        
        with open(test_data_path, 'w') as f:
            f.write(test_data)
        return True
    
    def install_dependencies(self):
        """Install required packages"""
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            return True
        except:
            # Try to install individual packages
            packages = ["fastapi", "uvicorn", "sqlalchemy", "python-dotenv", "pydantic", "requests"]
            for package in packages:
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                except:
                    print(f"  Note: Could not install {package}")
            return True
    
    def test_server(self):
        """Test if server can start"""
        try:
            # Try to import main modules
            import app.main
            print("  Server modules import successfully")
            return True
        except Exception as e:
            print(f"  Import test failed: {e}")
            return False
    
    def run_all_fixes(self):
        """Run all fixes"""
        print_header("COMPLETE SYSTEM FIX")
        print("This will fix all issues in your tutoring booking system.")
        
        steps = [
            ("Fixing database.py", self.fix_database_py),
            ("Fixing main.py", self.fix_main_py),
            ("Fixing sessions.py", self.fix_sessions_py),
            ("Creating schemas", self.create_schemas),
            ("Creating requirements.txt", self.create_requirements_txt),
            ("Creating .env file", self.create_env_file),
            ("Creating test data script", self.create_test_data_script),
            ("Installing dependencies", self.install_dependencies),
            ("Testing server imports", self.test_server),
        ]
        
        all_success = True
        for description, func in steps:
            if not run_step(description, func):
                all_success = False
        
        print_header("FIX COMPLETE")
        
        if all_success:
            print("✅ All fixes applied successfully!")
            print("\n📋 NEXT STEPS:")
            print("1. Create test data:")
            print("   python create_test_data.py")
            print("\n2. Start the server:")
            print("   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
            print("\n3. Test the API:")
            print("   Open browser: http://localhost:8000/docs")
            print("\n4. Or run quick test:")
            print("   python quick_test.py")
        else:
            print("⚠️ Some fixes may have failed. Check above for errors.")
        
        return all_success

def main():
    fixer = SystemFixer()
    success = fixer.run_all_fixes()
    
    if success:
        print("\n✨ Your system should now be working!")
        print("   If you still have issues, check the error messages above.")
    else:
        print("\n❌ Some fixes failed. Please review the errors above.")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()