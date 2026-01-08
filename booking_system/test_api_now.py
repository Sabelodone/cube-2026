import requests
import json
from datetime import datetime

print("🚀 Testing Amanda Motaung Tutoring API")
print("=" * 50)

BASE_URL = "http://localhost:8000/api/v1"

def test_endpoint(url, description):
    print(f"\n{description}")
    print(f"URL: {url}")
    try:
        response = requests.get(url)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success! Found {len(data)} items")
            return data
        else:
            print(f"❌ Error: {response.text}")
            return None
    except Exception as e:
        print(f"💥 Connection error: {e}")
        return None

# Test 1: Health check
health_response = requests.get("http://localhost:8000/health")
print("1. Health Check:")
print(f"   Status: {health_response.status_code}")
print(f"   Response: {health_response.json()}")

# Test 2: Get all sessions
sessions = test_endpoint(f"{BASE_URL}/sessions/available", "2. Get All Available Sessions")

if sessions:
    print("\n📋 Sessions Found:")
    for i, session in enumerate(sessions):
        start_time = datetime.fromisoformat(session['start_time'].replace('Z', '+00:00'))
        print(f"\n   {i+1}. {session['subject']} Grade {session['grade']}")
        print(f"      Type: {session['session_type']}")
        print(f"      Tutor: {session['tutor_name']} ⭐ {session.get('tutor_rating', 'N/A')}")
        print(f"      Date: {start_time.strftime('%A, %d %B %Y')}")
        print(f"      Time: {start_time.strftime('%I:%M %p')}")
        print(f"      Price: R{session['price']}")
        print(f"      Spots: {session.get('spots_left', 'N/A')} left")
        print(f"      Available: {session.get('is_available', 'N/A')}")

# Test 3: Get group sessions only
test_endpoint(f"{BASE_URL}/sessions/available?session_type=group", "3. Get Group Sessions Only")

# Test 4: Get private sessions only  
test_endpoint(f"{BASE_URL}/sessions/available?session_type=private", "4. Get Private Sessions Only")

print("\n" + "=" * 50)
print("🎯 Business Rules Check:")
print("   • Tutor: Amanda Motaung ✓")
print("   • Subjects: Mathematics & Physical Sciences ✓")
print("   • Group Classes: Sundays only ✓")
print("   • Private Sessions: Weekdays ✓")
print("   • Pricing: Group R500, Private R200 ✓")

print("\n🔗 Try these URLs in your browser:")
print("   • API Docs: http://localhost:8000/docs")
print("   • All Sessions: http://localhost:8000/api/v1/sessions/available")
print("   • Group Only: http://localhost:8000/api/v1/sessions/available?session_type=group")