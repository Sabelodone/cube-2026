# check_payfast_config.py
import sys
sys.path.append('.')

from app.core.config import settings

print("=" * 50)
print("PAYFAST CONFIGURATION CHECK")
print("=" * 50)

print(f"\n1. Basic Configuration:")
print(f"   Backend URL: {settings.BACKEND_URL}")
print(f"   Frontend URL: {settings.FRONTEND_URL}")

print(f"\n2. PayFast Settings:")
print(f"   Merchant ID: {settings.PAYFAST_MERCHANT_ID}")
print(f"   Merchant Key: {settings.PAYFAST_MERCHANT_KEY}")
print(f"   Sandbox Mode: {settings.PAYFAST_SANDBOX}")
print(f"   Passphrase: {'*** Set ***' if settings.PAYFAST_PASSPHRASE else 'Not set'}")

print(f"\n3. Payment URLs:")
print(f"   Return URL example: {settings.FRONTEND_URL}/payment/success")
print(f"   Cancel URL example: {settings.FRONTEND_URL}/payment/cancel")

# Check if PayFast service can be instantiated
try:
    from app.services.payment_service import PayFastService
    payfast = PayFastService()
    print(f"\n4. PayFastService:")
    print(f"   ✅ Service can be instantiated")
    
    # Try to create a test payment
    from app.db.models import Booking, BookingStatus, PaymentStatus
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    # Get a test booking
    booking = db.query(Booking).filter(
        Booking.booking_status == BookingStatus.PENDING
    ).first()
    
    if booking:
        print(f"\n5. Test Payment Creation:")
        print(f"   Using booking ID: {booking.id}")
        print(f"   Amount: R{booking.amount}")
        
        try:
            payment_data = payfast.create_payment(
                booking=booking,
                return_url=f"{settings.FRONTEND_URL}/payment/success",
                cancel_url=f"{settings.FRONTEND_URL}/payment/cancel"
            )
            print(f"   ✅ Payment data created:")
            print(f"     Payment URL: {payment_data.get('payment_url', 'N/A')[:80]}...")
            print(f"     Payment ID: {payment_data.get('payment_id', 'N/A')}")
        except Exception as e:
            print(f"   ❌ Error creating payment: {e}")
    
    db.close()
    
except Exception as e:
    print(f"\n❌ PayFastService error: {e}")
    import traceback
    traceback.print_exc()

print(f"\n" + "=" * 50)