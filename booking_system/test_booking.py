import requests

BASE_URL = "http://localhost:8000/api/v1"

print("📝 Testing Booking Functionality")
print("=" * 50)

# 1. Get available sessions
print("\n1. Getting available sessions...")
response = requests.get(f"{BASE_URL}/sessions/available")
if response.status_code != 200:
    print(f"❌ Failed to get sessions: {response.text}")
    exit()

sessions = response.json()
if not sessions:
    print("❌ No sessions available to book")
    exit()

print(f"✅ Found {len(sessions)} sessions")

# 2. Try to book the first available session
first_session = sessions[0]
print(f"\n2. Booking: {first_session['subject']} Grade {first_session['grade']}")

booking_data = {
    "session_id": first_session["id"],
    "student_name": "Test Student",
    "student_email": "test@example.com",
    "student_phone": "+27 11 222 3333"
}

print(f"   Booking data: {booking_data}")

booking_response = requests.post(f"{BASE_URL}/bookings/", json=booking_data)

if booking_response.status_code == 200:
    booking = booking_response.json()
    print(f"\n✅ Booking successful!")
    print(f"   Booking ID: {booking['id']}")
    print(f"   Student: {booking['student_name']}")
    print(f"   Status: {booking['status']}")
    print(f"   Amount: R{booking['amount_paid']}")
else:
    print(f"\n❌ Booking failed: {booking_response.status_code}")
    print(f"   Error: {booking_response.text}")

# 3. Check updated session availability
print(f"\n3. Checking updated session availability...")
session_response = requests.get(f"{BASE_URL}/sessions/{first_session['id']}")
if session_response.status_code == 200:
    updated_session = session_response.json()
    print(f"   Session {updated_session['id']}: {updated_session['subject']} Grade {updated_session['grade']}")
    print(f"   Current students: {updated_session['current_students']}/{updated_session['max_students']}")
    print(f"   Spots left: {updated_session.get('spots_left', 'N/A')}")
    print(f"   Available: {updated_session.get('is_available', 'N/A')}")

print("\n" + "=" * 50)
print("🎉 Booking system test complete!")