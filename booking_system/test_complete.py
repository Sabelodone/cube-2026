# test_complete_payment_flow_fixed.py
import requests
import json
import time

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"  # Your frontend URL

print("=" * 70)
print("COMPLETE PAYMENT FLOW TEST (Simulating Frontend to PayFast)")
print("=" * 70)

# Step 1: Create booking
print("\n1. 📝 Creating booking (frontend simulation)...")
booking_data = {
    "session_id": 1,
    "student_name": "Payment Test Student",
    "student_email": "payment@test.com",
    "student_phone": "0712345678",
    "grade": 12,
    "subject": "Mathematics"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/v1/bookings/",
        json=booking_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        booking = response.json()
        booking_id = booking["id"]
        print(f"   ✅ Booking created: ID {booking_id}")
        print(f"   📊 Details: {booking['student_name']}, Grade {booking.get('grade') or booking.get('student_grade')}, {booking.get('subject') or booking.get('student_subject')}")
        print(f"   💰 Amount: R{booking['amount']}")
    else:
        print(f"   ❌ Failed to create booking: {response.status_code}")
        print(f"   Error: {response.text}")
        exit(1)
        
except Exception as e:
    print(f"   ❌ Error creating booking: {e}")
    exit(1)

# Step 2: Initiate payment
print("\n2. 💳 Initiating payment (PaymentModal simulation)...")
payment_request = {
    "booking_id": booking_id,
    "return_url": f"{FRONTEND_URL}/payment/success",
    "cancel_url": f"{FRONTEND_URL}/payment/cancel"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/v1/payments/initiate",
        json=payment_request,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        payment = response.json()
        print(f"   ✅ Payment initiated!")
        print(f"   🔗 Payment URL: {payment['payment_url']}")
        print(f"   🆔 Payment ID: {payment['payment_id']}")
    else:
        print(f"   ❌ Failed to initiate payment: {response.status_code}")
        print(f"   Error: {response.text}")
        
except Exception as e:
    print(f"   ❌ Error initiating payment: {e}")

# Step 3: Check booking status
print("\n3. 🔍 Checking booking status...")
try:
    response = requests.get(f"{BASE_URL}/api/v1/bookings/{booking_id}/status")
    if response.status_code == 200:
        status = response.json()
        print(f"   📋 Status:")
        print(f"     Booking: {status.get('booking_status')}")
        print(f"     Payment: {status.get('payment_status')}")
        print(f"     Reference: {status.get('payment_reference')}")
    else:
        print(f"   ❌ Failed to get status: {response.text}")
        
except Exception as e:
    print(f"   ❌ Error checking status: {e}")

# Step 4: Simulate PayFast callback (COMPLETE)
print("\n4. 🔄 Simulating PayFast COMPLETE callback...")
callback_data = {
    "payment_status": "COMPLETE",  # PayFast sends this
    "merchant_order_id": str(booking_id),
    "pf_payment_id": f"PF_{booking_id}_{int(time.time())}",
    "amount_gross": "500.00",
    "amount_fee": "15.00",
    "amount_net": "485.00",
    "item_name": "Tutoring Session Booking"
}

try:
    # Note: PayFast sends form data, not JSON
    response = requests.post(
        f"{BASE_URL}/api/v1/payments/callback",
        data=callback_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    print(f"   📞 Callback response: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ Callback processed: {result}")
    else:
        print(f"   ❌ Callback failed: {response.text}")
        
except Exception as e:
    print(f"   ❌ Error in callback: {e}")

# Step 5: Final verification
print("\n5. ✅ Final verification...")
try:
    response = requests.get(f"{BASE_URL}/api/v1/bookings/{booking_id}")
    if response.status_code == 200:
        final_booking = response.json()
        print(f"   📊 Final status:")
        print(f"     Booking Status: {final_booking.get('booking_status')}")
        print(f"     Payment Status: {final_booking.get('payment_status')}")
        print(f"     Paid at: {final_booking.get('paid_at')}")
        
        # Check if payment is marked as COMPLETE
        if final_booking.get('payment_status') == "COMPLETE":
            print(f"     ✅ Payment marked as COMPLETE!")
        else:
            print(f"     ⚠️  Payment status: {final_booking.get('payment_status')}")
            
    else:
        print(f"   ❌ Failed to get final booking: {response.text}")
        
except Exception as e:
    print(f"   ❌ Error in final verification: {e}")

print("\n" + "=" * 70)
print("🎊 PAYMENT FLOW TEST COMPLETED!")
print("=" * 70)