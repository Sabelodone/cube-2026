# debug_booking_fixed.py
import requests
import json

BASE_URL = "http://localhost:8000"

def test_booking_creation():
    print("Testing booking creation...")
    
    # Correct endpoint
    url = f"{BASE_URL}/api/v1/bookings/"
    
    booking_data = {
        "session_id": 1,
        "student_name": "Test Student",
        "student_email": "test@example.com",
        "student_phone": "1234567890",
        "grade": 12,
        "subject": "Mathematics"
    }
    
    try:
        response = requests.post(
            url,
            json=booking_data,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Booking created successfully!")
            print(json.dumps(response.json(), indent=2))
        else:
            print("❌ Failed to create booking")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_booking_creation()