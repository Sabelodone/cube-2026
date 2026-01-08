# quick_test.py - Fixed version
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(method, endpoint, data=None, params=None):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    
    print(f"\n[TEST] {method} {url}")
    if params:
        print(f"Params: {params}")
    
    try:
        if method == "GET":
            response = requests.get(url, params=params, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        elif method == "PUT":
            response = requests.put(url, json=data, timeout=10)
        elif method == "DELETE":
            response = requests.delete(url, timeout=10)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code < 400:
            try:
                result = response.json()
                if isinstance(result, list):
                    print(f"Response: {len(result)} items")
                    if result:
                        print(f"First item: {json.dumps(result[0], indent=2)[:200]}...")
                else:
                    print(f"Response: {json.dumps(result, indent=2)[:300]}...")
                return True, result
            except:
                print(f"Response: {response.text[:200]}")
                return True, response.text
        else:
            print(f"Error: {response.text[:200]}")
            return False, response.text
            
    except requests.ConnectionError:
        print("[ERROR] Connection failed! Is the server running?")
        print("        Start server with: python -m uvicorn app.main:app --reload")
        return False, None
    except Exception as e:
        print(f"[ERROR] {e}")
        return False, None

def wait_for_server(max_attempts=10):
    """Wait for server to start"""
    print("Waiting for server to start...")
    for i in range(max_attempts):
        try:
            response = requests.get(f"{BASE_URL}/", timeout=2)
            if response.status_code == 200:
                print("Server is running!")
                return True
        except:
            pass
        
        if i < max_attempts - 1:
            print(f"Attempt {i+1}/{max_attempts}...")
            time.sleep(2)
    
    print("Server didn't start in time.")
    return False

def main():
    print("="*70)
    print("QUICK API TEST SUITE")
    print("="*70)
    
    # Wait for server
    if not wait_for_server():
        print("\nStarting server automatically...")
        import subprocess
        import sys
        # Start server in background
        server_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ])
        print("Server started. Waiting 5 seconds...")
        time.sleep(5)
    
    # Test basic endpoints
    print("\n" + "="*70)
    print("1. Testing Basic Endpoints")
    print("="*70)
    
    test_endpoint("GET", "/")
    test_endpoint("GET", "/health")
    test_endpoint("GET", "/api/v1")
    
    # Test sessions
    print("\n" + "="*70)
    print("2. Testing Session Endpoints")
    print("="*70)
    
    # Get available sessions
    success, sessions = test_endpoint("GET", "/api/v1/sessions/available")
    
    if success and sessions:
        if len(sessions) > 0:
            print(f"\nFound {len(sessions)} available sessions")
            
            # Test with filters
            print("\n" + "="*70)
            print("3. Testing Filters")
            print("="*70)
            
            test_endpoint("GET", "/api/v1/sessions/available", 
                         params={"subject": "Mathematics", "grade": "12"})
            test_endpoint("GET", "/api/v1/sessions/available", 
                         params={"session_type": "group"})
            
            # Try to get a specific session
            first_session = sessions[0]
            session_id = first_session.get('id')
            if session_id:
                test_endpoint("GET", f"/api/v1/sessions/{session_id}")
        else:
            print("\nNo sessions found. Did you create test data?")
            print("Run: python create_test_data.py")
    else:
        print("\nFailed to get sessions. Check server logs.")
    
    # Test other endpoints
    print("\n" + "="*70)
    print("4. Testing Other Endpoints")
    print("="*70)
    
    test_endpoint("GET", "/api/v1/sessions/")
    
    print("\n" + "="*70)
    print("TEST COMPLETE")
    print("="*70)
    print("\nNext steps:")
    print("1. View full API documentation: http://localhost:8000/docs")
    print("2. Create a booking (example shown in Swagger UI)")
    print("3. Test payment endpoints")
    print("\nTo create test data: python create_test_data.py")

if __name__ == "__main__":
    main()