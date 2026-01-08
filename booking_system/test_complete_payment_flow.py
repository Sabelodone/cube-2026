# test_complete_payment_flow.py
import sys
import requests
import time
from datetime import datetime

print("=" * 80)
print("PAYMENT FLOW TEST - SIMPLE VERSION")
print("=" * 80)

def test_backend_endpoints():
    """Test if backend endpoints are accessible"""
    print("\n🔍 Testing backend endpoints...")
    
    endpoints = [
        ("GET", "/", "Root endpoint"),
        ("GET", "/health", "Health check"),
        ("GET", "/api/v1/sessions/1", "Get session 1"),
        ("GET", "/api/v1/bookings/", "List bookings"),
    ]
    
    base_url = "http://localhost:8000"
    
    for method, endpoint, description in endpoints:
        try:
            url = f"{base_url}{endpoint}"
            if method == "GET":
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, timeout=5)
            
            print(f"   {description:20} -> Status: {response.status_code}")
            if response.status_code >= 400:
                print(f"      Error: {response.text[:100]}")
                
        except Exception as e:
            print(f"   {description:20} -> ERROR: {e}")
            return False
    
    return True

def create_test_booking():
    """Create a test booking"""
    print("\n📝 Creating test booking...")
    
    # Create unique test data
    timestamp = datetime.now().strftime("%H%M%S")
    
    booking_data = {
        "session_id": 1,
        "student_name": f"Test Student {timestamp}",
        "student_email": f"test.student.{timestamp}@example.com",
        "student_phone": f"+2711{timestamp[:6]}",
        "grade": 12,
        "subject": "Mathematics"
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/bookings/",
            json=booking_data,
            timeout=10
        )
        
        if response.status_code == 200:
            booking = response.json()
            print(f"   ✅ Booking created successfully!")
            print(f"   📋 Booking ID: {booking['id']}")
            print(f"   👤 Student: {booking['student_name']}")
            print(f"   💰 Amount: R{booking['amount']}")
            print(f"   📧 Email: {booking['student_email']}")
            return booking
        else:
            print(f"   ❌ Failed to create booking: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"   ❌ Exception creating booking: {e}")
        return None

def initiate_payment(booking_id, amount):
    """Initiate payment for booking"""
    print(f"\n💳 Initiating payment for booking {booking_id}...")
    
    payment_request = {
        "booking_id": booking_id,
        "return_url": f"http://localhost:3000/payment/success?booking={booking_id}",
        "cancel_url": "http://localhost:3000/payment/cancel"
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/payments/initiate",
            json=payment_request,
            timeout=10
        )
        
        if response.status_code == 200:
            payment_data = response.json()
            print(f"   ✅ Payment initiated successfully!")
            print(f"   🔗 Payment URL: {payment_data.get('payment_url', 'N/A')[:60]}...")
            print(f"   🆔 Payment ID: {payment_data.get('payment_id', 'N/A')}")
            print(f"   📊 Booking ID: {payment_data.get('booking_id', 'N/A')}")
            return payment_data
        else:
            print(f"   ❌ Payment initiation failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"   ❌ Exception initiating payment: {e}")
        return None

def simulate_payfast_callback(booking_id, payment_id):
    """Simulate PayFast COMPLETE callback"""
    print(f"\n🔄 Simulating PayFast COMPLETE callback...")
    
    callback_data = {
        "m_payment_id": str(booking_id),
        "pf_payment_id": payment_id,
        "payment_status": "COMPLETE",
        "item_name": "Tutoring Session - Mathematics Grade 12",
        "amount_gross": "500.00",
        "merchant_order_id": str(booking_id),
        "name_first": "Test",
        "name_last": "Student",
        "email_address": f"test{booking_id}@example.com",
        "cell_number": "+27110000000",
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/payments/callback",
            data=callback_data,
            timeout=10
        )
        
        print(f"   📞 Callback response: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Callback processed successfully!")
            print(f"   📋 Booking {result.get('booking_id', 'N/A')} -> {result.get('booking_status', 'N/A')}")
            return True
        else:
            print(f"   ❌ Callback failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Exception in callback: {e}")
        return False

def check_booking_status(booking_id):
    """Check booking payment status"""
    print(f"\n📊 Checking booking {booking_id} status...")
    
    try:
        response = requests.get(
            f"http://localhost:8000/api/v1/payments/{booking_id}/status",
            timeout=10
        )
        
        if response.status_code == 200:
            status = response.json()
            print(f"   ✅ Status retrieved successfully!")
            print(f"   📋 Booking Details:")
            print(f"     Booking ID: {status.get('booking_id', 'N/A')}")
            print(f"     Booking Status: {status.get('booking_status', 'N/A')}")
            print(f"     Payment Status: {status.get('payment_status', 'N/A')}")
            print(f"     Payment Reference: {status.get('payment_reference', 'N/A')}")
            print(f"     Amount: R{status.get('amount', 'N/A')}")
            print(f"     Paid at: {status.get('paid_at', 'Not paid yet')}")
            
            # Check if payment is complete
            payment_status = status.get('payment_status', '').upper()
            if payment_status == "COMPLETE":
                print(f"   🎉 PAYMENT IS COMPLETE!")
                return True, status
            else:
                print(f"   ⚠️  Payment status is: {payment_status}")
                return False, status
        else:
            print(f"   ❌ Failed to get status: {response.status_code}")
            print(f"   Error: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"   ❌ Exception checking status: {e}")
        return False, None

def check_session_update(session_id):
    """Check if session student count updated"""
    print(f"\n👥 Checking session {session_id} enrollment...")
    
    try:
        response = requests.get(
            f"http://localhost:8000/api/v1/sessions/{session_id}",
            timeout=10
        )
        
        if response.status_code == 200:
            session = response.json()
            print(f"   ✅ Session retrieved successfully!")
            print(f"   📚 Session Details:")
            print(f"     ID: {session.get('id', 'N/A')}")
            print(f"     Subject: {session.get('subject', 'N/A')}")
            print(f"     Grade: {session.get('grade', 'N/A')}")
            print(f"     Tutor: {session.get('tutor_name', 'N/A')}")
            print(f"     Students: {session.get('current_students', 'N/A')}/{session.get('max_students', 'N/A')}")
            print(f"     Spots left: {session.get('spots_left', 'N/A')}")
            print(f"     Price: R{session.get('price', 'N/A')}")
            
            if session.get('current_students', 0) > 0:
                print(f"   ✅ Student count has increased!")
                return True
            else:
                print(f"   ⚠️  No students enrolled yet")
                return False
        else:
            print(f"   ❌ Failed to get session: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Exception checking session: {e}")
        return False

def main():
    """Run the complete payment flow test"""
    
    print("🚀 Starting payment flow test...")
    
    # Step 1: Check backend
    if not test_backend_endpoints():
        print("\n❌ Backend endpoints not accessible")
        print("   Make sure FastAPI server is running: uvicorn app.main:app --reload")
        return False
    
    # Step 2: Create booking
    booking = create_test_booking()
    if not booking:
        return False
    
    booking_id = booking['id']
    session_id = booking['session_id']
    amount = booking['amount']
    
    # Step 3: Initiate payment
    payment_data = initiate_payment(booking_id, amount)
    if not payment_data:
        return False
    
    payment_id = payment_data.get('payment_id', f"PF_{booking_id}")
    
    # Step 4: Check initial status (should be PENDING)
    print(f"\n⏳ Checking initial status (should be PENDING)...")
    initial_ok, initial_status = check_booking_status(booking_id)
    
    if initial_status and initial_status.get('payment_status') != "PENDING":
        print(f"   ⚠️  Initial status is not PENDING: {initial_status.get('payment_status')}")
    
    # Step 5: Simulate PayFast callback
    time.sleep(1)  # Small delay
    callback_success = simulate_payfast_callback(booking_id, payment_id)
    if not callback_success:
        return False
    
    # Step 6: Check final status (should be COMPLETE)
    time.sleep(1)  # Wait for processing
    print(f"\n✅ Checking final status (should be COMPLETE)...")
    final_ok, final_status = check_booking_status(booking_id)
    
    # Step 7: Check session update
    session_updated = check_session_update(session_id)
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 TEST SUMMARY")
    print("=" * 80)
    
    print(f"Booking Created:      ✅ ID {booking_id}")
    print(f"Payment Initiated:    ✅ {payment_id}")
    print(f"Callback Processed:   {'✅' if callback_success else '❌'}")
    print(f"Payment Status:       {final_status.get('payment_status', 'UNKNOWN') if final_status else 'UNKNOWN'}")
    print(f"Session Updated:      {'✅' if session_updated else '❌'}")
    
    if final_status and final_status.get('payment_status') == "COMPLETE":
        print(f"\n🎉 PAYMENT FLOW TEST PASSED!")
        print(f"   Booking {booking_id} successfully paid and confirmed")
        return True
    else:
        print(f"\n❌ PAYMENT FLOW TEST FAILED")
        print(f"   Final payment status: {final_status.get('payment_status', 'UNKNOWN') if final_status else 'UNKNOWN'}")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n" + "=" * 80)
            print("✨ ALL TESTS PASSED SUCCESSFULLY! ✨")
            print("=" * 80)
        else:
            print("\n" + "=" * 80)
            print("💥 TESTS FAILED 💥")
            print("=" * 80)
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)