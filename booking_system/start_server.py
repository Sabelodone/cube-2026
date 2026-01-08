# start_server.py - Simple server starter
import subprocess
import sys
import time
import requests

def check_server():
    """Check if server is running"""
    try:
        response = requests.get("http://localhost:8000/", timeout=2)
        return response.status_code == 200
    except:
        return False

def main():
    print("🚀 Starting Tutoring Booking System")
    print("="*50)
    
    if check_server():
        print("✅ Server is already running!")
        print("\n📚 API Documentation: http://localhost:8000/docs")
        print("🔍 Quick test: python quick_test.py")
        return
    
    print("Starting server...")
    print("\nStarting: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("\nServer will be available at: http://localhost:8000")
    print("Press Ctrl+C to stop\n")
    
    # Start the server
    try:
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ])
        
        # Wait a bit for server to start
        time.sleep(3)
        
        # Check if server started successfully
        if check_server():
            print("\n✅ Server started successfully!")
            print("\n📚 Useful URLs:")
            print("   - API Documentation: http://localhost:8000/docs")
            print("   - ReDoc: http://localhost:8000/redoc")
            print("   - Health check: http://localhost:8000/health")
            print("\n🔧 Next steps:")
            print("   - Create test data: python create_test_data.py")
            print("   - Run tests: python quick_test.py")
        else:
            print("\n⚠️  Server might not have started. Check for errors above.")
        
        # Keep running until interrupted
        process.wait()
        
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")

if __name__ == "__main__":
    main()