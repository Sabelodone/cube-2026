# check_payfast_service.py
import sys
sys.path.append('.')

from app.services.payment_service import PayFastService

print("Checking PayFastService...")

try:
    payfast = PayFastService()
    
    print(f"\n1. PayFastService attributes:")
    attributes = dir(payfast)
    
    # Look for important attributes
    important_attrs = ['merchant_id', 'merchant_key', 'sandbox', 'passphrase', 'create_payment']
    
    for attr in important_attrs:
        if hasattr(payfast, attr):
            value = getattr(payfast, attr)
            if attr in ['merchant_key', 'passphrase'] and value:
                print(f"   ✅ {attr}: {'*** Set ***'}")
            else:
                print(f"   ✅ {attr}: {value}")
        else:
            print(f"   ❌ {attr}: Not found")
    
    # Check the class definition
    print(f"\n2. PayFastService class source:")
    import inspect
    source = inspect.getsource(PayFastService)
    print(source[:500])  # First 500 chars
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()