"""
Test endpoints after fixes
"""
import requests
import json

def test_endpoints_after_fix():
    """Test all endpoints"""
    
    print("🧪 TESTING AFTER FIXES")
    print("="*60)
    
    base_url = "http://localhost:8000"
    
    endpoints = [
        ("/health", "GET", "Health check"),
        ("/config", "GET", "Configuration"),
        ("/api/v1/sessions/available", "GET", "Sessions (original - might be broken)"),
        ("/api/v1/sessions/available-fixed", "GET", "Sessions (fixed version)"),
        ("/api/v1/bookings/", "POST", "Create booking"),
    ]
    
    for endpoint, method, description in endpoints:
        print(f"\n🔍 {description}:")
        print(f"   {method} {endpoint}")
        
        try:
            if method == "GET":
                response = requests.get(f"{base_url}{endpoint}", timeout=10)
            elif method == "POST" and "booking" in description.lower():
                # Test booking creation
                booking_data = {
                    "session_id": 1,
                    "student_name": "Quick Test",
                    "student_email": "quick@test.com",
                    "student_phone": "1234567890"
                }
                response = requests.post(f"{base_url}{endpoint}", json=booking_data, timeout=10)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code in [200, 201]:
                print(f"   ✅ Success!")
                
                if endpoint == "/api/v1/sessions/available-fixed":
                    try:
                        sessions = response.json()
                        if isinstance(sessions, list):
                            print(f"   📊 Found {len(sessions)} sessions")
                            if len(sessions) > 0:
                                session = sessions[0]
                                print(f"   📅 First session:")
                                print(f"      Subject: {session.get('subject')}")
                                print(f"      Grade: {session.get('grade')}")
                                print(f"      Tutor: {session.get('tutor_name')}")
                                print(f"      Price: R{session.get('price')}")
                    except:
                        print(f"   Response: {response.text[:200]}")
                elif endpoint == "/api/v1/bookings/":
                    try:
                        booking = response.json()
                        print(f"   📝 Booking created:")
                        print(f"      ID: {booking.get('id')}")
                        print(f"      Student: {booking.get('student_name')}")
                        print(f"      Amount: R{booking.get('amount')}")
                    except:
                        print(f"   Response: {response.text[:200]}")
                        
            elif response.status_code == 500:
                print(f"   ❌ 500 Internal Server Error")
                print(f"   Error: {response.text[:300]}")
            elif response.status_code == 404:
                print(f"   ⚠️  404 Not Found (endpoint doesn't exist)")
            else:
                print(f"   Response: {response.text[:200]}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    print("""
💡 RECOMMENDATIONS:

1. If /api/v1/sessions/available returns 500:
   - Check your FastAPI error logs
   - Use the debug tool to find the exact error
   - Add the fixed endpoint temporarily

2. If bookings work (200 OK):
   - Your booking endpoint is working!
   - 200 is acceptable instead of 201

3. Next steps:
   - Fix the sessions endpoint 500 error
   - Test with your actual frontend
   - Monitor for any other issues
""")

def quick_status_check():
    """Quick status check"""
    print("\n⚡ QUICK STATUS CHECK")
    
    base_url = "http://localhost:8000"
    
    # Check if API is running
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI is running")
        else:
            print(f"⚠️  Health check: {response.status_code}")
    except:
        print("❌ FastAPI not running")
        return
    
    # Check database via API
    try:
        response = requests.get(f"{base_url}/api/v1/sessions/available", timeout=5)
        if response.status_code == 200:
            print("✅ Sessions endpoint: WORKING")
        elif response.status_code == 500:
            print("❌ Sessions endpoint: 500 ERROR (needs fix)")
        else:
            print(f"⚠️  Sessions endpoint: {response.status_code}")
    except:
        print("❌ Cannot test sessions endpoint")
    
    # Check bookings
    try:
        booking_data = {
            "session_id": 1,
            "student_name": "Status Check",
            "student_email": "status@check.com",
            "student_phone": "0000000000"
        }
        response = requests.post(f"{base_url}/api/v1/bookings/", json=booking_data, timeout=5)
        if response.status_code in [200, 201]:
            print("✅ Bookings endpoint: WORKING")
        else:
            print(f"⚠️  Bookings endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ Bookings endpoint error: {e}")

if __name__ == "__main__":
    print("🎯 Testing After Fixes")
    print("="*60)
    
    quick_status_check()
    print("\n")
    test_endpoints_after_fix()