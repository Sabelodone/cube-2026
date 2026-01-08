# test_callback_format.py
import requests

# Simulate what PayFast would send
test_callback_data = {
    "payment_status": "COMPLETE",  # or "complete" or "COMPLETED"
    "merchant_order_id": "PF_25_20260106130556",
    "payment_id": "123456789",
    "amount_gross": "500.00",
    "item_name": "Session Booking"
}

print("Testing different status formats:")
print(f"1. 'COMPLETE' -> {test_callback_data['payment_status'].upper()}")
print(f"2. 'complete' -> {test_callback_data['payment_status'].lower()}")
print(f"3. 'Completed' -> {test_callback_data['payment_status'].capitalize()}")

# Check your enum values
from app.schemas.booking import PaymentStatus
print("\nYour PaymentStatus enum values:")
for status in PaymentStatus:
    print(f"  - {status.value}")