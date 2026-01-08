"""
Simple starter script for Tutoring Booking System
"""
import subprocess
import sys
import time

def main():
    print("=" * 60)
    print("TUTORING BOOKING SYSTEM - QUICK START")
    print("=" * 60)
    
    print("\n1. Setting up database...")
    try:
        result = subprocess.run([sys.executable, "raw_sql_setup.py"], 
                              capture_output=True, text=True)
        print(result.stdout)
        if result.returncode != 0:
            print("[ERROR] Database setup failed")
            print(result.stderr)
            return
    except Exception as e:
        print(f"[ERROR] {e}")
        return
    
    print("\n2. Starting server...")
    print("Server will start on: http://localhost:8000")
    print("API docs: http://localhost:8000/docs")
    print("Health check: http://localhost:8000/health")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Start server
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n[ERROR] Server failed: {e}")

if __name__ == "__main__":
    main()
