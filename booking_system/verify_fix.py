# verify_fix.py
from app.db.models import PaymentStatus, BookingStatus
from app.schemas.booking import PaymentStatus as SchemaPaymentStatus, BookingStatus as SchemaBookingStatus

print("=== VERIFYING ENUM VALUES ===")
print("\n1. Database Enums:")
print(f"   PaymentStatus.COMPLETE = '{PaymentStatus.COMPLETE.value}'")
print(f"   PaymentStatus.PENDING = '{PaymentStatus.PENDING.value}'")
print(f"   BookingStatus.PAID = '{BookingStatus.PAID.value}'")

print("\n2. Schema Enums:")
print(f"   PaymentStatus.COMPLETE = '{SchemaPaymentStatus.COMPLETE.value}'")
print(f"   PaymentStatus.PENDING = '{SchemaPaymentStatus.PENDING.value}'")
print(f"   BookingStatus.PAID = '{SchemaBookingStatus.PAID.value}'")

print("\n3. PayFast Compatibility Check:")
payfast_status = "COMPLETE"
print(f"   PayFast sends: '{payfast_status}'")
print(f"   Matches PaymentStatus.COMPLETE? {payfast_status == PaymentStatus.COMPLETE.value}")
print(f"   Matches SchemaPaymentStatus.COMPLETE? {payfast_status == SchemaPaymentStatus.COMPLETE.value}")

if (payfast_status == PaymentStatus.COMPLETE.value and 
    payfast_status == SchemaPaymentStatus.COMPLETE.value):
    print("\n✅ SUCCESS! All enums match PayFast format!")
else:
    print("\n❌ ERROR: Enums don't match PayFast format!")