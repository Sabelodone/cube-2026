# test_booking_correct_url.py
import requests
import json

BASE_URL = "http://localhost:8000"

def test_booking_creation():
    print("Testing booking creation with correct URL...")
    
    # Test data - make sure session_id 1 exists
    booking_data = {
        "session_id": 1,
        "student_name": "Test Student",
        "student_email": "test@example.com",
        "student_phone": "1234567890",
        "grade": 12,
        "subject": "Mathematics"
    }
    
    # CORRECT URL for your API
    url = f"{BASE_URL}/api/v1/bookings/"
    
    print(f"POST to: {url}")
    print(f"Data: {json.dumps(booking_data, indent=2)}")
    
    try:
        response = requests.post(
            url,
            json=booking_data,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ SUCCESS!")
            result = response.json()
            print(f"Booking ID: {result.get('id')}")
            print(f"Student: {result.get('student_name')}")
            print(f"Grade: {result.get('student_grade')} / {result.get('grade')}")
            print(f"Subject: {result.get('student_subject')} / {result.get('subject')}")
            return True
        elif response.status_code == 404:
            print("❌ 404 Not Found - Check if endpoint exists")
            print(f"Response: {response.text}")
        elif response.status_code == 422:
            print("❌ 422 Validation Error")
            try:
                errors = response.json()
                print(f"Validation errors: {json.dumps(errors, indent=2)}")
            except:
                print(f"Response: {response.text}")
        elif response.status_code == 500:
            print("❌ 500 Internal Server Error")
            print(f"Response: {response.text}")
        else:
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running:")
        print("   Run: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    return False

if __name__ == "__main__":
    test_booking_creation()