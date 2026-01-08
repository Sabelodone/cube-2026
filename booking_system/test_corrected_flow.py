# test_corrected_flow.py
import requests
import json

print("Testing corrected booking flow (grade/subject from session)")
print("=" * 60)

# 1. Get available sessions
print("\n1. Fetching available sessions...")
response = requests.get("http://localhost:8000/api/v1/sessions/available")
sessions = response.json()

if not sessions:
    print("❌ No sessions available")
    exit()

session = sessions[0]
print(f"✅ Selected session:")
print(f"   ID: {session['id']}")
print(f"   Subject: {session['subject']}")
print(f"   Grade: {session['grade']}")

# 2. Create booking WITHOUT specifying grade/subject
print(f"\n2. Creating booking for session {session['id']}...")

booking_data = {
    "session_id": session['id'],  # Only session_id, no grade/subject
    "student_name": "Correct Flow Test",
    "student_email": "correct.flow@example.com",
    "student_phone": "+27112223333"
    # NO grade or subject fields!
}

print(f"   Sending: {json.dumps(booking_data, indent=2)}")

response = requests.post(
    "http://localhost:8000/api/v1/bookings/",
    json=booking_data
)

if response.status_code == 200:
    booking = response.json()
    print(f"✅ Booking created: ID {booking['id']}")
    print(f"   Student: {booking['student_name']}")
    print(f"   Session ID: {booking['session_id']}")
    
    # Check if booking has correct grade/subject from session
    if 'student_grade' in booking:
        print(f"   ✓ Grade from session: {booking.get('student_grade')}")
    if 'student_subject' in booking:
        print(f"   ✓ Subject from session: {booking.get('student_subject')}")
    if 'grade' in booking:
        print(f"   ✓ Alias grade: {booking.get('grade')}")
    if 'subject' in booking:
        print(f"   ✓ Alias subject: {booking.get('subject')}")
        
elif response.status_code == 400:
    error_data = response.json()
    print(f"❌ Booking failed (validation error): {error_data.get('detail', 'Unknown error')}")
    print("This means the schema still requires grade/subject")
else:
    print(f"❌ Booking failed: {response.status_code} - {response.text}")

print("\n" + "=" * 60)
print("Test complete!")