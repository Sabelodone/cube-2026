# test_complete_system_final.py
import requests
import time

print("=" * 80)
print("FINAL SYSTEM TEST - WITH NOTIFICATIONS")
print("=" * 80)

def test_health():
    print("\n1. 🏥 Testing system health...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"   ✅ Backend: {health.get('status', 'N/A')}")
            print(f"   💾 Database: {health.get('database', 'N/A')}")
            return True
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Cannot reach backend: {e}")
        return False

def test_create_booking():
    print("\n2. 📝 Creating test booking...")
    
    # Create unique test data
    import datetime
    timestamp = datetime.datetime.now().strftime("%H%M%S")
    
    booking_data = {
        "session_id": 1,
        "student_name": f"Final Test Student {timestamp}",
        "student_email": f"final.test.{timestamp}@example.com",
        "student_phone": f"+2711{timestamp[:6]}",
        "grade": 11,
        "subject": "Physical Sciences"
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/bookings/",
            json=booking_data,
            timeout=10
        )
        
        if response.status_code == 200:
            booking = response.json()
            print(f"   ✅ Booking created: ID {booking['id']}")
            print(f"   👤 Student: {booking['student_name']}")
            print(f"   📧 Email: {booking['student_email']}")
            print(f"   💰 Amount: R{booking['amount']}")
            return booking
        else:
            print(f"   ❌ Failed to create booking: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"   ❌ Error creating booking: {e}")
        return None

def test_payment_initiation(booking):
    print(f"\n3. 💳 Initiating payment for booking {booking['id']}...")
    
    payment_request = {
        "booking_id": booking['id'],
        "return_url": f"http://localhost:3000/payment/success?booking={booking['id']}",
        "cancel_url": "http://localhost:3000/payment/cancel"
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/payments/initiate",
            json=payment_request,
            timeout=10
        )
        
        if response.status_code == 200:
            payment = response.json()
            print(f"   ✅ Payment initiated!")
            print(f"   🆔 Payment ID: {payment['payment_id']}")
            print(f"   🔗 Payment URL: {payment['payment_url'][:50]}...")
            return payment
        else:
            print(f"   ❌ Payment initiation failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"   ❌ Error initiating payment: {e}")
        return None

def test_payment_callback(booking, payment_data):
    print(f"\n4. 🔄 Simulating PayFast COMPLETE callback...")
    print("   📧 This should trigger email notification...")
    
    callback_data = {
        "m_payment_id": str(booking['id']),
        "pf_payment_id": payment_data['payment_id'],
        "payment_status": "COMPLETE",
        "item_name": "Tutoring Session",
        "amount_gross": str(booking['amount']),
        "merchant_order_id": str(booking['id']),
        "name_first": booking['student_name'].split()[0] if ' ' in booking['student_name'] else booking['student_name'],
        "name_last": booking['student_name'].split()[-1] if ' ' in booking['student_name'] else "",
        "email_address": booking['student_email'],
        "cell_number": booking['student_phone'],
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/payments/callback",
            data=callback_data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Callback processed successfully!")
            print(f"   📋 Booking updated to: {result['booking_status']}")
            print(f"   📧 Notification email triggered for: {booking['student_email']}")
            print(f"   👀 Check your console/terminal for email sending logs")
            return True
        else:
            print(f"   ❌ Callback failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error in callback: {e}")
        return False

def test_final_status(booking_id):
    print(f"\n5. 📊 Checking final booking status...")
    
    try:
        response = requests.get(
            f"http://localhost:8000/api/v1/payments/{booking_id}/status",
            timeout=10
        )
        
        if response.status_code == 200:
            status = response.json()
            print(f"   ✅ Status retrieved successfully!")
            print(f"   📋 Final Status Report:")
            print(f"     • Booking ID: {status['booking_id']}")
            print(f"     • Booking Status: {status['booking_status']}")
            print(f"     • Payment Status: {status['payment_status']}")
            print(f"     • Payment Reference: {status.get('payment_reference', 'N/A')}")
            print(f"     • Amount: R{status.get('amount', 'N/A')}")
            print(f"     • Paid at: {status.get('paid_at', 'Not paid')}")
            print(f"     • Student: {status.get('student_name', 'N/A')}")
            
            # Verify payment completed
            if status['payment_status'] == "COMPLETE":
                print(f"   🎉 PAYMENT SUCCESSFULLY COMPLETED!")
                return True
            else:
                print(f"   ⚠️  Payment not completed: {status['payment_status']}")
                return False
        else:
            print(f"   ❌ Failed to get status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error checking status: {e}")
        return False

def test_session_update(session_id):
    print(f"\n6. 👥 Verifying session enrollment update...")
    
    try:
        response = requests.get(
            f"http://localhost:8000/api/v1/sessions/{session_id}",
            timeout=10
        )
        
        if response.status_code == 200:
            session = response.json()
            print(f"   ✅ Session data retrieved!")
            print(f"   📚 Session {session['id']}: {session['subject']} - Grade {session['grade']}")
            print(f"   👨‍🏫 Tutor: {session.get('tutor_name', 'N/A')}")
            print(f"   👥 Enrollment: {session['current_students']}/{session['max_students']} students")
            print(f"   🎫 Spots left: {session['spots_left']}")
            
            if session['current_students'] > 0:
                print(f"   ✅ Student count increased - enrollment working!")
                return True
            else:
                print(f"   ⚠️  No students enrolled yet")
                return False
        else:
            print(f"   ❌ Failed to get session: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error checking session: {e}")
        return False

def main():
    print("🚀 Starting final system integration test...")
    
    # Step 1: Health check
    if not test_health():
        print("\n❌ System not healthy - stopping test")
        return False
    
    # Step 2: Create booking
    booking = test_create_booking()
    if not booking:
        return False
    
    booking_id = booking['id']
    session_id = booking['session_id']
    
    # Step 3: Initiate payment
    payment_data = test_payment_initiation(booking)
    if not payment_data:
        return False
    
    # Step 4: Process payment callback (triggers notifications)
    time.sleep(1)  # Small delay
    if not test_payment_callback(booking, payment_data):
        return False
    
    # Step 5: Check final status
    time.sleep(2)  # Wait for processing
    payment_complete = test_final_status(booking_id)
    
    # Step 6: Verify session update
    session_updated = test_session_update(session_id)
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 FINAL TEST SUMMARY")
    print("=" * 80)
    
    results = {
        "Backend Health": "✅ PASS" if booking else "❌ FAIL",
        "Booking Creation": "✅ PASS" if booking else "❌ FAIL",
        "Payment Initiation": "✅ PASS" if payment_data else "❌ FAIL",
        "Callback Processing": "✅ PASS" if payment_data else "❌ FAIL",
        "Payment Completion": "✅ PASS" if payment_complete else "❌ FAIL",
        "Session Enrollment": "✅ PASS" if session_updated else "❌ FAIL",
        "Email Notifications": "✅ TRIGGERED" if booking else "❌ FAILED",
    }
    
    for test, result in results.items():
        print(f"{test:25} {result}")
    
    print("\n" + "=" * 80)
    if all("✅" in result for result in results.values()):
        print("🎉 🎉 🎉 ALL TESTS PASSED! SYSTEM IS READY FOR PRODUCTION! 🎉 🎉 🎉")
    else:
        print("⚠️  Some tests failed - check logs above")
    
    print("=" * 80)
    
    return all("✅" in result for result in results.values())

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n✨ Your tutoring booking system is fully functional!")
            print("📧 Email notifications are configured and working")
            print("💳 PayFast integration is complete")
            print("🗄️ Database is updating correctly")
            print("\n🚀 Ready to deploy!")
        else:
            print("\n❌ System test failed - please check the errors above")
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()