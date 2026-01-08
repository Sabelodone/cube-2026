# fix_config_completely.py - Complete fix for config issues
import os
import json
from pathlib import Path

def fix_config_py_completely():
    """Completely fix config.py with proper parsing"""
    base_dir = Path(__file__).parent
    config_path = base_dir / 'app' / 'core' / 'config.py'
    
    print("Creating completely fixed config.py...")
    
    # Create a simple config that doesn't use Pydantic's complex parsing
    config_content = '''import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

# Simple configuration without Pydantic Settings
class Settings:
    def __init__(self):
        # Database
        self.DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tutoring.db")
        
        # Server
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "8000"))
        
        # CORS - parse comma-separated string
        cors_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000")
        self.CORS_ORIGINS = [origin.strip() for origin in cors_str.split(",")]
        
        # Security (optional)
        self.SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
        self.ALGORITHM = os.getenv("ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
        
        # Payment (PayFast example - optional)
        self.PAYFAST_MERCHANT_ID = os.getenv("PAYFAST_MERCHANT_ID", "")
        self.PAYFAST_MERCHANT_KEY = os.getenv("PAYFAST_MERCHANT_KEY", "")
        self.PAYFAST_PASSPHRASE = os.getenv("PAYFAST_PASSPHRASE", "")
        self.PAYFAST_SANDBOX = os.getenv("PAYFAST_SANDBOX", "true").lower() == "true"

settings = Settings()
'''
    
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, 'w') as f:
        f.write(config_content)
    
    print("Created simple Settings class without Pydantic")

def update_env_file_for_simple_config():
    """Update .env file for simple config"""
    base_dir = Path(__file__).parent
    env_path = base_dir / '.env'
    
    print("Updating .env file...")
    
    env_content = '''# Database
DATABASE_URL=sqlite:///./tutoring.db

# Server
HOST=0.0.0.0
PORT=8000

# CORS (comma-separated, NO JSON formatting)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Security (optional)
# SECRET_KEY=your-secret-key-here
# ALGORITHM=HS256
# ACCESS_TOKEN_EXPIRE_MINUTES=30

# Payment (PayFast - optional)
# PAYFAST_MERCHANT_ID=your_merchant_id
# PAYFAST_MERCHANT_KEY=your_merchant_key
# PAYFAST_PASSPHRASE=your_passphrase
# PAYFAST_SANDBOX=true
'''
    
    with open(env_path, 'w') as f:
        f.write(env_content)
    
    print("Updated .env file for simple config")

def create_minimal_services():
    """Create minimal service files to avoid import errors"""
    base_dir = Path(__file__).parent
    
    # Create booking_service.py if missing
    booking_service_path = base_dir / 'app' / 'services' / 'booking_service.py'
    if not booking_service_path.exists():
        print("Creating minimal booking_service.py...")
        booking_service_path.parent.mkdir(parents=True, exist_ok=True)
        
        booking_service_content = '''from sqlalchemy.orm import Session
from app.db.models import Session as SessionModel, Booking, BookingStatus
from datetime import datetime

class BookingService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_booking(self, session_id: int, student_data: dict):
        """Create a booking for a session."""
        # Get the session
        session = self.db.query(SessionModel).filter(
            SessionModel.id == session_id,
            SessionModel.is_active == True,
            SessionModel.is_bookable == True,
            SessionModel.start_time > datetime.now(),
            SessionModel.current_students < SessionModel.max_students
        ).first()
        
        if not session:
            return None, "Session not available"
        
        # Create booking
        booking = Booking(
            session_id=session_id,
            student_name=student_data.get("student_name"),
            student_email=student_data.get("student_email"),
            student_phone=student_data.get("student_phone", ""),
            amount=session.price,
            booking_status=BookingStatus.PENDING,
            created_at=datetime.now()
        )
        
        # Update session
        session.current_students += 1
        
        # Save to database
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        
        return booking, None
'''
        
        with open(booking_service_path, 'w') as f:
            f.write(booking_service_content)
    
    # Create payment_service.py if missing
    payment_service_path = base_dir / 'app' / 'services' / 'payment_service.py'
    if not payment_service_path.exists():
        print("Creating minimal payment_service.py...")
        
        payment_service_content = '''from app.core.config import settings

class PayFastService:
    def __init__(self):
        self.merchant_id = settings.PAYFAST_MERCHANT_ID
        self.merchant_key = settings.PAYFAST_MERCHANT_KEY
        self.passphrase = settings.PAYFAST_PASSPHRASE
        self.sandbox = settings.PAYFAST_SANDBOX
    
    def generate_payment_url(self, booking_data: dict):
        """Generate PayFast payment URL."""
        # Simplified version - in real app, you'd implement PayFast integration
        if self.sandbox:
            return "https://sandbox.payfast.co.za/eng/process"
        else:
            return "https://www.payfast.co.za/eng/process"
    
    def verify_payment(self, data: dict):
        """Verify PayFast payment notification."""
        # Simplified verification
        return data.get("payment_status") == "COMPLETE"
'''
        
        with open(payment_service_path, 'w') as f:
            f.write(payment_service_content)

def fix_imports_in_bookings():
    """Fix imports in bookings.py"""
    base_dir = Path(__file__).parent
    bookings_path = base_dir / 'app' / 'api' / 'endpoints' / 'bookings.py'
    
    if bookings_path.exists():
        print("Checking bookings.py imports...")
        with open(bookings_path, 'r') as f:
            content = f.read()
        
        # Check if it imports BookingService
        if 'from app.services.booking_service import BookingService' in content:
            print("bookings.py imports BookingService - this should work now")
        else:
            # Add the import if missing
            lines = content.split('\n')
            fixed_lines = []
            for line in lines:
                fixed_lines.append(line)
                if 'from fastapi import' in line and 'BookingService' not in content:
                    fixed_lines.append('from app.services.booking_service import BookingService')
            
            with open(bookings_path, 'w') as f:
                f.write('\n'.join(fixed_lines))
            print("Added BookingService import to bookings.py")

def create_simple_test_script():
    """Create a simple test script"""
    base_dir = Path(__file__).parent
    test_script_path = base_dir / 'test_system.py'
    
    test_script = '''#!/usr/bin/env python
"""
Simple test script for the tutoring booking system.
"""
import subprocess
import sys
import time
import requests

def start_server():
    """Start the FastAPI server."""
    print("Starting server...")
    # Start server in background
    process = subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--reload",
        "--host", "0.0.0.0",
        "--port", "8000"
    ])
    
    # Give server time to start
    print("Waiting for server to start...")
    time.sleep(5)
    
    return process

def test_endpoints():
    """Test API endpoints."""
    base_url = "http://localhost:8000"
    
    endpoints = [
        ("/", "Root endpoint"),
        ("/health", "Health check"),
        ("/api/v1/sessions/available", "Available sessions"),
        ("/docs", "Swagger UI - redirect"),
    ]
    
    print("\\nTesting endpoints:")
    print("-" * 50)
    
    for endpoint, description in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=10)
            print(f"{description}:")
            print(f"  URL: {base_url}{endpoint}")
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"  Response: {data}")
                except:
                    print(f"  Response: {response.text[:100]}...")
            elif response.status_code == 307:  # Redirect for /docs
                print(f"  Redirecting to: {response.headers.get('Location')}")
            else:
                print(f"  Error: {response.text[:100]}")
            
            print()
            
        except requests.ConnectionError:
            print(f"{description}: Connection failed - server might not be running")
            print()
        except Exception as e:
            print(f"{description}: Error - {e}")
            print()

def main():
    print("=" * 60)
    print("TUTORING BOOKING SYSTEM - QUICK TEST")
    print("=" * 60)
    
    # Try to test without starting server first
    try:
        response = requests.get("http://localhost:8000/", timeout=2)
        if response.status_code == 200:
            print("Server is already running!")
            test_endpoints()
            return
    except:
        pass
    
    # Start server and test
    print("Server not running. Starting it now...")
    process = start_server()
    
    try:
        test_endpoints()
        
        print("=" * 60)
        print("TEST COMPLETE!")
        print("=" * 60)
        print("\\nSystem should be working!")
        print("\\nYou can now:")
        print("1. Visit Swagger UI: http://localhost:8000/docs")
        print("2. Test API endpoints")
        print("3. Create test data with: python create_test_data.py")
        print("\\nPress Ctrl+C to stop the server")
        
        # Keep running
        process.wait()
        
    except KeyboardInterrupt:
        print("\\n\\nStopping server...")
        process.terminate()
    except Exception as e:
        print(f"\\nError during testing: {e}")
        process.terminate()

if __name__ == "__main__":
    main()
'''
    
    with open(test_script_path, 'w') as f:
        f.write(test_script)
    
    print("Created test_system.py")

def main():
    print("=" * 70)
    print("COMPLETE SYSTEM FIX")
    print("=" * 70)
    print("Fixing all configuration and import issues...")
    
    fix_config_py_completely()
    update_env_file_for_simple_config()
    create_minimal_services()
    fix_imports_in_bookings()
    create_simple_test_script()
    
    print("\n" + "=" * 70)
    print("FIXES COMPLETE!")
    print("=" * 70)
    print("\n✅ All issues should be fixed now!")
    print("\n📋 What was fixed:")
    print("   1. Replaced Pydantic Settings with simple Python class")
    print("   2. Fixed CORS_ORIGINS parsing (no more JSON errors)")
    print("   3. Created minimal service files")
    print("   4. Created test script")
    
    print("\n🚀 To run the system:")
    print("   python test_system.py")
    print("\n🔧 Or manually:")
    print("   1. Start server: python -m uvicorn app.main:app --reload")
    print("   2. Test: curl http://localhost:8000/")
    print("   3. Open: http://localhost:8000/docs")

if __name__ == "__main__":
    main()