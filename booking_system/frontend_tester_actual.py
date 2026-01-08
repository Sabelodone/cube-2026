"""
Frontend tester for your ACTUAL FastAPI structure
"""
import requests
import sqlite3
import json
from datetime import datetime
import time

class ActualFastAPITester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.results = []
        
    def print_header(self, text):
        print(f"\n{'='*60}")
        print(f" {text}")
        print(f"{'='*60}")
    
    def test_endpoint(self, endpoint, method="GET", data=None, params=None, expected_status=200):
        """Test an endpoint"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            start_time = time.time()
            
            if method == "GET":
                response = self.session.get(url, params=params, timeout=10)
            elif method == "POST":
                response = self.session.post(url, json=data, timeout=10)
            else:
                return False, None
            
            response_time = time.time() - start_time
            
            success = response.status_code == expected_status
            result = {
                "endpoint": endpoint,
                "method": method,
                "status": response.status_code,
                "expected": expected_status,
                "success": success,
                "response_time": response_time,
                "url": url
            }
            self.results.append(result)
            
            if success:
                print(f"✅ {method} {endpoint} - {response.status_code} ({response_time:.2f}s)")
            else:
                print(f"❌ {method} {endpoint} - {response.status_code} (expected {expected_status})")
                if response.text:
                    print(f"   Response: {response.text[:500]}")
            
            return success, response
            
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to {url}")
            print("   Make sure FastAPI is running: uvicorn main:app --reload")
            return False, None
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False, None
    
    def check_api_structure(self):
        """Check your actual API structure"""
        self.print_header("YOUR ACTUAL API STRUCTURE")
        
        # Your actual endpoints (from discovery)
        endpoints = [
            ("/", "GET", "Root endpoint"),
            ("/health", "GET", "Health check"),
            ("/config", "GET", "Configuration"),
            ("/api/v1/sessions/available", "GET", "Available sessions"),
            ("/api/v1/sessions/", "POST", "Create session"),
            ("/api/v1/bookings/", "POST", "Create booking"),
            ("/api/v1/payments/initiate", "POST", "Initiate payment"),
        ]
        
        print("📋 Your API endpoints:")
        for endpoint, method, description in endpoints:
            print(f"  {method} {endpoint} - {description}")
        
        # Test each endpoint
        print("\n🧪 Testing endpoints:")
        for endpoint, method, description in endpoints:
            if method == "GET":
                self.test_endpoint(endpoint, "GET")
            elif method == "POST" and "create" in description.lower():
                # Only test GET endpoints for now
                pass
    
    def test_health_endpoint(self):
        """Test the actual health endpoint"""
        self.print_header("TESTING HEALTH ENDPOINT")
        
        # You have /health, not /api/v1/health
        success, response = self.test_endpoint("/health", "GET")
        
        if success and response:
            try:
                data = response.json()
                print(f"   Status: {data.get('status', 'N/A')}")
                print(f"   Database: {data.get('database', 'N/A')}")
                print(f"   Service: {data.get('service', 'N/A')}")
            except:
                print(f"   Response: {response.text[:200]}")
    
    def test_sessions_endpoint(self):
        """Test the sessions endpoint"""
        self.print_header("TESTING SESSIONS ENDPOINT")
        
        # Test without parameters
        print("1. Testing /api/v1/sessions/available:")
        success, response = self.test_endpoint("/api/v1/sessions/available", "GET")
        
        if success and response:
            try:
                sessions = response.json()
                if isinstance(sessions, list):
                    print(f"   ✅ Found {len(sessions)} sessions")
                    
                    # Show session details
                    for i, session in enumerate(sessions[:3]):  # Show first 3
                        available = session.get('max_students', 0) - session.get('current_students', 0)
                        print(f"   {i+1}. {session.get('subject', 'N/A')} (Grade {session.get('grade', 'N/A')})")
                        print(f"      Tutor: {session.get('tutor_name', 'N/A')}")
                        print(f"      Price: R{session.get('price', 0):.2f} | Available: {available}")
                else:
                    print(f"   Response type: {type(sessions)}")
                    print(f"   Response: {sessions}")
            except Exception as e:
                print(f"   ❌ Could not parse response: {e}")
                print(f"   Raw response: {response.text[:500]}")
        
        # Test with session_type parameter
        print("\n2. Testing with session_type='group':")
        success, response = self.test_endpoint(
            "/api/v1/sessions/available", 
            "GET", 
            params={"session_type": "group"}
        )
        
        if success and response:
            try:
                sessions = response.json()
                if isinstance(sessions, list):
                    print(f"   ✅ Found {len(sessions)} group sessions")
            except:
                pass
    
    def test_create_booking(self, session_id=None):
        """Test creating a booking"""
        self.print_header("TESTING BOOKING CREATION")
        
        # If no session_id provided, get one from database
        if not session_id:
            try:
                conn = sqlite3.connect('tutoring.db')
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id FROM sessions 
                    WHERE is_active = 1 
                    AND current_students < max_students
                    LIMIT 1
                """)
                result = cursor.fetchone()
                conn.close()
                
                if result:
                    session_id = result[0]
                    print(f"   Found available session ID: {session_id}")
                else:
                    print("   ❌ No available sessions found")
                    return
            except Exception as e:
                print(f"   ❌ Database error: {e}")
                return
        
        # Create booking data
        booking_data = {
            "session_id": session_id,
            "student_name": "Test Student Frontend",
            "student_email": "frontend_test@email.com",
            "student_phone": "0123456789",
            "student_grade": "12",
            "notes": "Test booking from frontend tester"
        }
        
        # Your actual endpoint is /api/v1/bookings/ (with trailing slash)
        success, response = self.test_endpoint(
            "/api/v1/bookings/", 
            "POST", 
            data=booking_data,
            expected_status=201
        )
        
        if success and response:
            try:
                booking = response.json()
                print(f"   ✅ Booking created successfully!")
                print(f"   Booking ID: {booking.get('id', 'N/A')}")
                print(f"   Status: {booking.get('booking_status', 'N/A')}")
                print(f"   Amount: R{booking.get('amount', 0):.2f}")
                
                # Verify in database
                conn = sqlite3.connect('tutoring.db')
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM bookings WHERE student_email = ?", 
                             ("frontend_test@email.com",))
                count = cursor.fetchone()[0]
                conn.close()
                
                if count > 0:
                    print("   ✅ Booking verified in database")
                else:
                    print("   ⚠️  Booking not found in database")
                    
            except Exception as e:
                print(f"   ❌ Could not parse booking response: {e}")
    
    def test_payment_flow(self):
        """Test payment flow"""
        self.print_header("TESTING PAYMENT FLOW")
        
        # First create a booking
        print("1. Creating test booking for payment...")
        
        try:
            conn = sqlite3.connect('tutoring.db')
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM sessions 
                WHERE is_active = 1 
                AND current_students < max_students
                LIMIT 1
            """)
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                print("   ❌ No available sessions")
                return
                
            session_id = result[0]
            
            # Create booking
            booking_data = {
                "session_id": session_id,
                "student_name": "Payment Test Student",
                "student_email": "payment_test@email.com",
                "student_phone": "0987654321",
                "student_grade": "12"
            }
            
            success, response = self.test_endpoint(
                "/api/v1/bookings/", 
                "POST", 
                data=booking_data,
                expected_status=201
            )
            
            if success and response:
                booking = response.json()
                booking_id = booking.get('id')
                
                print(f"\n2. Testing payment initiation for booking {booking_id}...")
                
                payment_data = {
                    "booking_id": booking_id,
                    "payment_method": "card",
                    "amount": booking.get('amount', 500)
                }
                
                success, payment_response = self.test_endpoint(
                    "/api/v1/payments/initiate",
                    "POST",
                    data=payment_data
                )
                
                if success and payment_response:
                    try:
                        payment = payment_response.json()
                        print(f"   ✅ Payment initiated")
                        print(f"   Payment URL: {payment.get('payment_url', 'N/A')}")
                        print(f"   Reference: {payment.get('reference', 'N/A')}")
                    except:
                        print(f"   Response: {payment_response.text[:200]}")
                        
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    def check_database_state(self):
        """Check database state"""
        self.print_header("DATABASE STATE")
        
        try:
            conn = sqlite3.connect('tutoring.db')
            cursor = conn.cursor()
            
            # Get counts
            cursor.execute("SELECT COUNT(*) FROM sessions")
            total_sessions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM sessions WHERE is_active = 1")
            active_sessions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM bookings")
            total_bookings = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE payment_status = 'paid'")
            paid_bookings = cursor.fetchone()[0]
            
            print(f"📊 Database Summary:")
            print(f"  Total sessions: {total_sessions}")
            print(f"  Active sessions: {active_sessions}")
            print(f"  Total bookings: {total_bookings}")
            print(f"  Paid bookings: {paid_bookings}")
            
            # Show upcoming sessions
            print(f"\n📅 Upcoming Sessions (next 5):")
            cursor.execute("""
                SELECT id, subject, grade, start_time, session_type, 
                       price, current_students, max_students
                FROM sessions 
                WHERE is_active = 1
                ORDER BY start_time 
                LIMIT 5
            """)
            
            for row in cursor.fetchall():
                available = row[7] - row[6]
                status = "🟢 OPEN" if available > 0 else "🔴 FULL"
                print(f"  ID: {row[0]} | {row[1]} Grade {row[2]}")
                print(f"     {row[3][:16]} | {row[4]} | R{row[5]:.2f}")
                print(f"     {row[6]}/{row[7]} students | {status}")
                print()
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Database error: {e}")
    
    def generate_report(self):
        """Generate test report"""
        self.print_header("TEST REPORT")
        
        if not self.results:
            print("No tests were run.")
            return
        
        total = len(self.results)
        passed = sum(1 for r in self.results if r['success'])
        failed = total - passed
        
        print(f"\n📊 Test Results:")
        print(f"   Total tests: {total}")
        print(f"   Passed: {passed}")
        print(f"   Failed: {failed}")
        print(f"   Success rate: {passed/total*100:.1f}%")
        
        # Show failed tests
        if failed > 0:
            print(f"\n🚨 Failed tests:")
            for result in self.results:
                if not result['success']:
                    print(f"   • {result['method']} {result['endpoint']}: {result['status']}")
        
        # Save report
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "base_url": self.base_url,
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "success_rate": passed/total*100
            },
            "details": self.results
        }
        
        filename = f"actual_api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n✅ Report saved to: {filename}")
        
        return passed == total
    
    def run_comprehensive_test(self):
        """Run comprehensive test for YOUR actual API"""
        print("🚀 COMPREHENSIVE FRONTEND TEST")
        print("Amanda Motaung Tutoring - YOUR ACTUAL API")
        print("="*60)
        
        self.check_api_structure()
        self.test_health_endpoint()
        self.test_sessions_endpoint()
        self.test_create_booking()
        self.test_payment_flow()
        self.check_database_state()
        
        all_passed = self.generate_report()
        
        print("\n" + "="*60)
        print("🎯 TESTING COMPLETE!")
        print("="*60)
        
        if all_passed:
            print("\n🎉 All tests passed! Your API is working correctly.")
        else:
            print(f"\n⚠️  Some tests failed. Check the errors above.")
        
        print(f"\n🔗 Your API endpoints:")
        print(f"   • API Docs: {self.base_url}/docs")
        print(f"   • Health: {self.base_url}/health")
        print(f"   • Sessions: {self.base_url}/api/v1/sessions/available")
        print(f"   • Bookings: {self.base_url}/api/v1/bookings/")
    
    def interactive_menu(self):
        """Interactive menu"""
        while True:
            print(f"\n{'='*60}")
            print(" FRONTEND TESTER - YOUR ACTUAL API")
            print(f"{'='*60}")
            print("1. Run Comprehensive Test")
            print("2. Check API Structure")
            print("3. Test Health Endpoint")
            print("4. Test Sessions Endpoint")
            print("5. Test Booking Creation")
            print("6. Test Payment Flow")
            print("7. Check Database State")
            print("8. Generate Report")
            print("9. Exit")
            print(f"{'='*60}")
            
            choice = input("\nSelect option (1-9): ").strip()
            
            if choice == '1':
                self.run_comprehensive_test()
                
            elif choice == '2':
                self.check_api_structure()
                
            elif choice == '3':
                self.test_health_endpoint()
                
            elif choice == '4':
                self.test_sessions_endpoint()
                
            elif choice == '5':
                session_id = input("Enter session ID (or press Enter to auto-find): ").strip()
                if session_id and session_id.isdigit():
                    self.test_create_booking(int(session_id))
                else:
                    self.test_create_booking()
                    
            elif choice == '6':
                self.test_payment_flow()
                
            elif choice == '7':
                self.check_database_state()
                
            elif choice == '8':
                self.generate_report()
                
            elif choice == '9':
                print("\n👋 Goodbye!")
                break
                
            else:
                print("Invalid option")
            
            input("\nPress Enter to continue...")

def main():
    print("🎓 Amanda Motaung Tutoring - Frontend Tester")
    print("(For YOUR actual FastAPI structure)")
    print("="*60)
    
    # Check if FastAPI is running
    try:
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI server detected")
            base_url = "http://localhost:8000"
        else:
            print("⚠️  FastAPI docs returned unexpected status")
            base_url = input("Enter FastAPI URL (default: http://localhost:8000): ").strip()
            base_url = base_url if base_url else "http://localhost:8000"
    except:
        print("❌ Cannot connect to FastAPI")
        print("\nStart your FastAPI server:")
        print("  uvicorn main:app --reload")
        
        base_url = input("\nEnter FastAPI URL (or press Enter to exit): ").strip()
        if not base_url:
            return
        if not base_url.startswith("http"):
            base_url = f"http://{base_url}"
    
    tester = ActualFastAPITester(base_url)
    tester.interactive_menu()

if __name__ == "__main__":
    main()