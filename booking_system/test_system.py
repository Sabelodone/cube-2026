#!/usr/bin/env python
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
    
    print("\nTesting endpoints:")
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
        print("\nSystem should be working!")
        print("\nYou can now:")
        print("1. Visit Swagger UI: http://localhost:8000/docs")
        print("2. Test API endpoints")
        print("3. Create test data with: python create_test_data.py")
        print("\nPress Ctrl+C to stop the server")
        
        # Keep running
        process.wait()
        
    except KeyboardInterrupt:
        print("\n\nStopping server...")
        process.terminate()
    except Exception as e:
        print(f"\nError during testing: {e}")
        process.terminate()

if __name__ == "__main__":
    main()
