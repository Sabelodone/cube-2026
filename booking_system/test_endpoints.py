# test_endpoints.py
import requests

BASE_URL = "http://localhost:8000"

print("Testing API endpoints...")
print("=" * 50)

# Test basic endpoints
endpoints = [
    ("GET", "/"),
    ("GET", "/health"),
    ("GET", "/config"),
    ("GET", "/api/v1/payments/callback"),  # Should return 405 Method Not Allowed
    ("POST", "/api/v1/payments/callback"),  # Should work with proper data
]

for method, endpoint in endpoints:
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}")
        else:
            response = requests.post(f"{BASE_URL}{endpoint}")
        
        print(f"{method} {endpoint}: Status {response.status_code}")
        
        if response.status_code < 400:
            try:
                print(f"  Response: {response.json()}")
            except:
                print(f"  Response: {response.text}")
    except Exception as e:
        print(f"{method} {endpoint}: ERROR - {e}")
    print("-" * 30)

# Test POST with form data
print("\nTesting POST to callback with form data:")
try:
    response = requests.post(
        f"{BASE_URL}/api/v1/payments/callback",
        data={
            "m_payment_id": "37",
            "payment_status": "COMPLETE",
            "pf_payment_id": "test123",
            "amount_gross": "500.00"
        }
    )
    print(f"POST /api/v1/payments/callback: Status {response.status_code}")
    if response.status_code < 500:
        print(f"  Response: {response.json()}")
except Exception as e:
    print(f"POST /api/v1/payments/callback: ERROR - {e}")