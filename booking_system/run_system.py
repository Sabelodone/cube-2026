# run_system.py - Complete system setup and start
import os
import sys
import subprocess
import time
from pathlib import Path

def run_command(cmd, description):
    print(f"\n{'='*60}")
    print(f"📋 {description}")
    print(f"{'='*60}")
    print(f"$ {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ Success!")
        if result.stdout:
            print(f"Output: {result.stdout[:500]}...")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed!")
        print(f"Error: {e.stderr}")
        return False

def main():
    base_dir = Path(__file__).parent
    
    print("🚀 COMPLETE SYSTEM SETUP & START")
    print("="*60)
    
    # 1. Run system checker
    print("\n1️⃣  Running System Health Check...")
    os.chdir(base_dir)
    success = run_command(
        f"{sys.executable} system_check.py",
        "Checking system health and applying fixes"
    )
    
    if not success:
        print("⚠️  System check failed. Trying manual setup...")
    
    # 2. Install requirements
    print("\n2️⃣  Installing Requirements...")
    run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing Python packages"
    )
    
    # 3. Create test data
    print("\n3️⃣  Creating Test Data...")
    run_command(
        f"{sys.executable} create_test_data.py",
        "Creating test tutoring sessions"
    )
    
    # 4. Start the server
    print("\n4️⃣  Starting FastAPI Server...")
    print("\n🌐 Starting Uvicorn server on http://localhost:8000")
    print("📚 API Documentation will be available at:")
    print("   - Swagger UI: http://localhost:8000/docs")
    print("   - ReDoc:      http://localhost:8000/redoc")
    print("\n🔄 Server is starting... (Press Ctrl+C to stop)")
    
    # Start server in background
    try:
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except ImportError:
        print("❌ Uvicorn not installed. Starting with subprocess...")
        subprocess.Popen([
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ])
        
        # Give server time to start
        time.sleep(3)
        
        print("\n✅ Server should be running!")
        print("\n📋 Quick Test Commands:")
        print("   curl http://localhost:8000/")
        print("   curl http://localhost:8000/api/v1/sessions/available")
        
        # Keep script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Server stopped by user")

if __name__ == "__main__":
    main()