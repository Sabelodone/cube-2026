# test_payment_flow.py
import sys
sys.path.append('.')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.models import Booking, Session
from app.schemas.booking import BookingCreate
from datetime import datetime, timedelta
import requests

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

def test_payment_flow():
    print("=" * 60)
    print("PAYMENT FLOW TEST")
    print("=" * 60)
    
    try:
        # 1. Create a test booking first
        print("\n1. Creating test booking...")
        
        # Get or create a session
        session = db.query(Session).filter(Session.is_active == True).first()
        if not session:
            print("Creating test session...")
            session = Session(
                subject="Mathematics",
                grade="12",
                start_time=datetime.now() + timedelta(days=1),
                tutor_name="Test Tutor",
                price=500.0,
                session_type="group",
                max_students=10,
                current_students=0,
                is_active=True
            )
            db.add(session)
            db.commit()
            db.refresh(session)
        
        print(f"   Using session ID: {session.id}")
        print(f"   Price: R{session.price}")
        
        # Create booking via API
        booking_data = {
            "session_id": session.id,
            "student_name": "Payment Test Student",
            "student_email": "payment_test@example.com",
            "student_phone": "+27112223333",
            "grade": 12,
            "subject": "Mathematics"
        }
        
        print(f"\n   Creating booking via API...")
        response = requests.post(
            "http://localhost:8000/api/v1/bookings/",
            json=booking_data
        )
        
        if response.status_code != 200:
            print(f"   ❌ Failed to create booking: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
        
        booking = response.json()
        booking_id = booking['id']
        print(f"   ✅ Booking created! ID: {booking_id}")
        print(f"   Status: {booking['booking_status']}")
        print(f"   Amount: R{booking['amount']}")
        
        # 2. Test payment initiation
        print(f"\n2. Testing payment initiation...")
        
        payment_request = {
            "booking_id": booking_id,
            "return_url": "http://localhost:3000/payment/success",
            "cancel_url": "http://localhost:3000/payment/cancel"
        }
        
        print(f"   Initiating payment for booking {booking_id}...")
        payment_response = requests.post(
            f"http://localhost:8000/api/v1/bookings/{booking_id}/payment",
            json=payment_request
        )
        
        if payment_response.status_code == 200:
            payment_data = payment_response.json()
            print(f"   ✅ Payment initiated successfully!")
            print(f"   Payment URL: {payment_data['payment_url'][:80]}...")
            print(f"   Payment ID: {payment_data['payment_id']}")
            
            # Check if booking was updated with payment reference
            booking_check = requests.get(
                f"http://localhost:8000/api/v1/bookings/{booking_id}"
            )
            if booking_check.status_code == 200:
                updated_booking = booking_check.json()
                print(f"\n   Booking updated:")
                print(f"     Payment reference: {updated_booking.get('payment_reference')}")
                print(f"     Booking status: {updated_booking.get('booking_status')}")
        else:
            print(f"   ❌ Payment initiation failed: {payment_response.status_code}")
            print(f"   Error: {payment_response.text}")
            return False
        
        # 3. Test booking status endpoint
        print(f"\n3. Testing booking status endpoint...")
        
        status_response = requests.get(
            f"http://localhost:8000/api/v1/bookings/{booking_id}/status"
        )
        
        if status_response.status_code == 200:
            status_data = status_response.json()
            print(f"   ✅ Status retrieved:")
            print(f"     Booking ID: {status_data['booking_id']}")
            print(f"     Booking Status: {status_data['booking_status']}")
            print(f"     Payment Status: {status_data['payment_status']}")
            print(f"     Amount: R{status_data['amount']}")
        else:
            print(f"   ❌ Status check failed: {status_response.status_code}")
        
        # 4. Test session bookings endpoint
        print(f"\n4. Testing session bookings endpoint...")
        
        session_bookings_response = requests.get(
            f"http://localhost:8000/api/v1/bookings/session/{session.id}"
        )
        
        if session_bookings_response.status_code == 200:
            session_bookings = session_bookings_response.json()
            print(f"   ✅ Found {len(session_bookings)} booking(s) for session {session.id}")
            
            # Check if our test booking is there
            found = any(b['id'] == booking_id for b in session_bookings)
            if found:
                print(f"   ✅ Our test booking is in the list")
            else:
                print(f"   ❌ Our test booking not found in session bookings")
        else:
            print(f"   ❌ Session bookings failed: {session_bookings_response.status_code}")
        
        # 5. Test PayFast service (if available)
        print(f"\n5. Testing PayFast service configuration...")
        try:
            from app.services.payment_service import PayFastService
            payfast_service = PayFastService()
            print(f"   ✅ PayFastService imported successfully")
            print(f"   Merchant ID: {payfast_service.merchant_id}")
            print(f"   Sandbox mode: {payfast_service.sandbox}")
        except Exception as e:
            print(f"   ⚠️  PayFastService issues: {e}")
        
        print(f"\n" + "=" * 60)
        print(f"✅ PAYMENT FLOW TEST COMPLETED")
        print(f"=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error in payment flow test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    test_payment_flow()