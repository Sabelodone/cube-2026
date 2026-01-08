import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api/v1"

# Create Maths and Physical Sciences sessions for Grades 10-12
sessions = []

# Grade 10 Sessions
sessions.extend([
    {
        "subject": "Mathematics",
        "grade": 10,
        "session_type": "group",
        "start_time": "2026-01-11T10:00:00",
        "tutor_name": "Mr. David Wilson",
        "price": 450.00,
        "max_students": 15
    },
    {
        "subject": "Mathematics",
        "grade": 10,
        "session_type": "private",
        "start_time": "2026-01-11T14:00:00",
        "tutor_name": "Mr. David Wilson",
        "price": 650.00,
        "max_students": 1
    },
    {
        "subject": "Physical Sciences",
        "grade": 10,
        "session_type": "group",
        "start_time": "2026-01-12T10:00:00",
        "tutor_name": "Dr. Sarah Johnson",
        "price": 500.00,
        "max_students": 12
    }
])

# Grade 11 Sessions
sessions.extend([
    {
        "subject": "Mathematics",
        "grade": 11,
        "session_type": "group",
        "start_time": "2026-01-13T10:00:00",
        "tutor_name": "Prof. Michael Chen",
        "price": 550.00,
        "max_students": 15
    },
    {
        "subject": "Physical Sciences",
        "grade": 11,
        "session_type": "private",
        "start_time": "2026-01-13T15:00:00",
        "tutor_name": "Dr. Lisa Brown",
        "price": 750.00,
        "max_students": 1
    },
    {
        "subject": "Physical Sciences",
        "grade": 11,
        "session_type": "group",
        "start_time": "2026-01-14T11:00:00",
        "tutor_name": "Dr. Lisa Brown",
        "price": 600.00,
        "max_students": 10
    }
])

# Grade 12 Sessions
sessions.extend([
    {
        "subject": "Mathematics",
        "grade": 12,
        "session_type": "group",
        "start_time": "2026-01-15T09:00:00",
        "tutor_name": "Dr. James Miller",
        "price": 700.00,
        "max_students": 20
    },
    {
        "subject": "Mathematics",
        "grade": 12,
        "session_type": "private",
        "start_time": "2026-01-15T16:00:00",
        "tutor_name": "Dr. James Miller",
        "price": 850.00,
        "max_students": 1
    },
    {
        "subject": "Physical Sciences",
        "grade": 12,
        "session_type": "group",
        "start_time": "2026-01-16T10:00:00",
        "tutor_name": "Prof. Amanda Roberts",
        "price": 700.00,
        "max_students": 15
    },
    {
        "subject": "Physical Sciences",
        "grade": 12,
        "session_type": "private",
        "start_time": "2026-01-16T14:00:00",
        "tutor_name": "Prof. Amanda Roberts",
        "price": 900.00,
        "max_students": 1
    }
])

print("Creating Maths & Physical Sciences tutoring sessions for Grades 10-12...")
print("=" * 60)

for i, session in enumerate(sessions, 1):
    try:
        response = requests.post(f"{BASE_URL}/sessions/", json=session)
        if response.status_code == 200:
            print(f"✓ Session {i}: {session['subject']} Grade {session['grade']} - {session['session_type']} - R{session['price']}")
        else:
            print(f"✗ Failed: {session['subject']} Grade {session['grade']} - Status: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {session['subject']} - {e}")

print("=" * 60)
print(f"✅ Created {len(sessions)} sessions!")
print("\n📅 Available dates:")
print("• 2026-01-11: Maths Grade 10 (Group & Private)")
print("• 2026-01-12: Physical Sciences Grade 10 (Group)")
print("• 2026-01-13: Maths Grade 11 (Group), Physical Sciences Grade 11 (Private)")
print("• 2026-01-14: Physical Sciences Grade 11 (Group)")
print("• 2026-01-15: Maths Grade 12 (Group & Private)")
print("• 2026-01-16: Physical Sciences Grade 12 (Group & Private)")
print("\n🌐 Go to: http://localhost:3000/booking")
print("   Select dates above to see sessions!")