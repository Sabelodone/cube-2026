# test_complete_setup.py
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_all_components():
    print("=== Testing Complete Setup ===")
    
    # Test 1: Redis
    print("\n1. Testing Redis...")
    try:
        from app.services.cache_service import cache_service
        if cache_service.is_available():
            print("✅ Redis: Connected")
            
            # Test caching
            cache_service.cache_sessions("test", [{"id": 1, "name": "Test Session"}])
            cached = cache_service.get_cached_sessions("test")
            if cached:
                print("✅ Redis caching: Working")
            else:
                print("❌ Redis caching: Failed")
        else:
            print("❌ Redis: Not available")
    except Exception as e:
        print(f"❌ Redis test failed: {e}")
    
    # Test 2: Database
    print("\n2. Testing Database...")
    try:
        from app.db.database import get_db
        from app.db.models import Session
        from sqlalchemy import text
        
        db = next(get_db())
        result = db.execute(text("SELECT 1"))
        print("✅ Database: Connected")
        
        # Test models
        session_count = db.query(Session).count()
        print(f"✅ Database models: {session_count} sessions found")
        
        db.close()
    except Exception as e:
        print(f"❌ Database test failed: {e}")
    
    # Test 3: Cache Service
    print("\n3. Testing Cache Service Features...")
    try:
        from app.services.cache_service import cache_service
        
        # Test rate limiting
        allowed, remaining = cache_service.check_rate_limit("test:ratelimit", 5, 60)
        print(f"✅ Rate limiting: Allowed={allowed}, Remaining={remaining}")
        
        # Test locks
        lock_acquired = cache_service.acquire_booking_lock(1, "test@example.com")
        print(f"✅ Booking lock: {'Acquired' if lock_acquired else 'Failed'}")
        
        if lock_acquired:
            cache_service.release_booking_lock(1, "test@example.com")
            print("✅ Booking lock: Released")
        
        # Test queue
        position = cache_service.add_to_booking_queue(1, {"email": "test@example.com"})
        print(f"✅ Queue system: Position {position}")
        
    except Exception as e:
        print(f"❌ Cache service test failed: {e}")
    
    print("\n=== Setup Test Complete ===")

if __name__ == "__main__":
    test_all_components()