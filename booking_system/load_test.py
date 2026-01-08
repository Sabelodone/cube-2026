# load_test.py
import asyncio
import aiohttp
import time
import random
from typing import List
import statistics

BASE_URL = "http://localhost:8000/api/v1"

async def fetch_sessions(session: aiohttp.ClientSession):
    """Fetch available sessions"""
    async with session.get(f"{BASE_URL}/sessions/available") as response:
        if response.status == 200:
            data = await response.json()
            return len(data)
        return 0

async def create_booking(session: aiohttp.ClientSession, session_id: int, user_id: int):
    """Simulate booking creation"""
    booking_data = {
        "session_id": session_id,
        "student_name": f"Test User {user_id}",
        "student_email": f"user{user_id}@test.com",
        "student_phone": "+27123456789"
    }
    
    async with session.post(f"{BASE_URL}/bookings/", json=booking_data) as response:
        if response.status in [200, 201]:
            data = await response.json()
            return True, data.get("id")
        else:
            error = await response.text()
            return False, error

async def simulate_user(user_id: int, total_requests: int):
    """Simulate a user making requests"""
    async with aiohttp.ClientSession() as session:
        request_times = []
        
        for i in range(total_requests):
            start_time = time.time()
            
            # 70% chance to browse sessions, 30% chance to attempt booking
            if random.random() < 0.7:
                sessions_count = await fetch_sessions(session)
                action = f"fetched {sessions_count} sessions"
            else:
                # Try to book a random session (1-8 from your test data)
                session_id = random.randint(1, 8)
                success, result = await create_booking(session, session_id, user_id)
                action = f"booking {'successful' if success else 'failed'}: {result}"
            
            request_time = time.time() - start_time
            request_times.append(request_time)
            
            # Small delay between requests
            await asyncio.sleep(random.uniform(0.1, 0.5))
        
        return {
            "user_id": user_id,
            "total_requests": total_requests,
            "avg_response_time": statistics.mean(request_times),
            "max_response_time": max(request_times),
            "min_response_time": min(request_times)
        }

async def run_load_test(concurrent_users: int, requests_per_user: int):
    """Run load test with concurrent users"""
    print(f"🚀 Starting load test: {concurrent_users} users, {requests_per_user} requests each")
    print("=" * 50)
    
    start_time = time.time()
    
    # Create tasks for all users
    tasks = [
        simulate_user(user_id, requests_per_user)
        for user_id in range(concurrent_users)
    ]
    
    # Run all tasks concurrently
    results = await asyncio.gather(*tasks)
    
    total_time = time.time() - start_time
    total_requests = concurrent_users * requests_per_user
    
    # Calculate statistics
    avg_response_times = [r["avg_response_time"] for r in results]
    max_response_times = [r["max_response_time"] for r in results]
    
    print(f"\n📊 Load Test Results:")
    print(f"   Concurrent Users: {concurrent_users}")
    print(f"   Requests per User: {requests_per_user}")
    print(f"   Total Requests: {total_requests}")
    print(f"   Total Time: {total_time:.2f}s")
    print(f"   Requests per Second: {total_requests / total_time:.2f}")
    print(f"   Avg Response Time: {statistics.mean(avg_response_times):.3f}s")
    print(f"   Max Response Time: {max(max_response_times):.3f}s")
    print(f"   Min Response Time: {min([r['min_response_time'] for r in results]):.3f}s")
    
    # Check for slow requests
    slow_requests = sum(1 for time in max_response_times if time > 1.0)
    if slow_requests > 0:
        print(f"   ⚠️  Slow requests (>1s): {slow_requests}")
    
    return results

if __name__ == "__main__":
    import sys
    
    # Default test parameters
    concurrent_users = 10
    requests_per_user = 5
    
    if len(sys.argv) > 1:
        concurrent_users = int(sys.argv[1])
    if len(sys.argv) > 2:
        requests_per_user = int(sys.argv[2])
    
    print("🎯 Tutoring System Load Test")
    print("Testing Redis caching and concurrency handling...")
    print("Make sure the server is running: python -m uvicorn app.main:app")
    print()
    
    asyncio.run(run_load_test(concurrent_users, requests_per_user))