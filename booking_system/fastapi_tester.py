"""
Frontend Tester for Amanda Motaung Tutoring FastAPI System
"""
import requests
import json
import sqlite3
import webbrowser
from datetime import datetime
import time

class FastAPIFrontendTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.results = []
        
    def print_header(self, text):
        print(f"\n{'='*60}")
        print(f" {text}")
        print(f"{'='*60}")
    
    def print_success(self, text):
        print(f"✅ {text}")
    
    def print_error(self, text):
        print(f"❌ {text}")
    
    def print_info(self, text):
        print(f"ℹ️  {text}")
    
    def test_api_endpoint(self, endpoint, method="GET", data=None, params=None, expected_status=200):
        """Test API endpoint"""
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
                self.print_success(f"{method} {endpoint} - {response.status_code} ({response_time:.2f}s)")
            else:
                self.print_error(f"{method} {endpoint} - {response.status_code} (expected {expected_status})")
                if response.text:
                    print(f"   Response: {response.text[:200]}")
            
            return success, response
            
        except requests.exceptions.ConnectionError:
            self.print_error(f"Cannot connect to {url}")
            print("   Make sure FastAPI is running: uvicorn main:app --reload")
            return False, None
        except Exception as e:
            self.print_error(f"Error: {str(e)}")
            return False, None
    
    def check_system_health(self):
        """Check system health"""
        self.print_header("SYSTEM HEALTH CHECK")
        
        # Check FastAPI
        success, response = self.test_api_endpoint("/api/v1/health")
        if success and response:
            try:
                data = response.json()
                print(f"   Status: {data.get('status', 'N/A')}")
                print(f"   Database: {data.get('database', 'N/A')}")
                print(f"   Version: {data.get('version', 'N/A')}")
            except:
                pass
        
        # Check database directly
        self.print_info("Database check:")
        try:
            conn = sqlite3.connect('tutoring.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM sessions")
            sessions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM bookings")
            bookings = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM sessions WHERE tutor_name LIKE '%Amanda%'")
            amanda_sessions = cursor.fetchone()[0]
            
            print(f"   Total sessions: {sessions}")
            print(f"   Amanda's sessions: {amanda_sessions}")
            print(f"   Total bookings: {bookings}")
            
            conn.close()
            
            if amanda_sessions > 0:
                self.print_success("Amanda Motaung sessions found in database")
            else:
                self.print_error("No Amanda Motaung sessions found")
                
        except Exception as e:
            self.print_error(f"Database error: {e}")
    
    def test_business_rules(self):
        """Test Amanda's business rules"""
        self.print_header("BUSINESS RULES CHECK")
        
        try:
            conn = sqlite3.connect('tutoring.db')
            cursor = conn.cursor()
            
            # Rule 1: Tutor must be Amanda Motaung
            cursor.execute("SELECT COUNT(*) FROM sessions WHERE tutor_name != 'Amanda Motaung'")
            other_tutors = cursor.fetchone()[0]
            
            if other_tutors == 0:
                self.print_success("Rule 1: All sessions by Amanda Motaung")
            else:
                self.print_error(f"Rule 1: {other_tutors} sessions by other tutors")
            
            # Rule 2: Group sessions = R500
            cursor.execute("SELECT COUNT(*) FROM sessions WHERE session_type = 'group' AND price != 500.00")
            wrong_group_price = cursor.fetchone()[0]
            
            if wrong_group_price == 0:
                self.print_success("Rule 2: All group sessions are R500")
            else:
                self.print_error(f"Rule 2: {wrong_group_price} group sessions with wrong price")
            
            # Rule 3: Private sessions = R200
            cursor.execute("SELECT COUNT(*) FROM sessions WHERE session_type = 'private' AND price != 200.00")
            wrong_private_price = cursor.fetchone()[0]
            
            if wrong_private_price == 0:
                self.print_success("Rule 3: All private sessions are R200")
            else:
                self.print_error(f"Rule 3: {wrong_private_price} private sessions with wrong price")
            
            # Rule 4: Only Mathematics and Physical Sciences
            cursor.execute("SELECT DISTINCT subject FROM sessions")
            subjects = [row[0] for row in cursor.fetchall()]
            allowed = ['Mathematics', 'Physical Sciences']
            invalid = [s for s in subjects if s not in allowed]
            
            if not invalid:
                self.print_success("Rule 4: Only Mathematics and Physical Sciences")
            else:
                self.print_error(f"Rule 4: Invalid subjects found: {invalid}")
            
            conn.close()
            
        except Exception as e:
            self.print_error(f"Business rules check error: {e}")
    
    def test_frontend_pages(self):
        """Test frontend pages via API"""
        self.print_header("FRONTEND API TESTING")
        
        endpoints = [
            ("/api/v1/sessions/available", "GET", {}, "Available sessions"),
            ("/api/v1/sessions/available?session_type=group", "GET", {}, "Group sessions"),
            ("/api/v1/sessions/available?session_type=private", "GET", {}, "Private sessions"),
        ]
        
        for endpoint, method, params, description in endpoints:
            print(f"\n🔍 {description}:")
            success, response = self.test_api_endpoint(endpoint, method, params=params)
            
            if success and response:
                try:
                    data = response.json()
                    if isinstance(data, list):
                        print(f"   Found {len(data)} sessions")
                        if len(data) > 0:
                            for i, session in enumerate(data[:3]):
                                available = session.get('max_students', 0) - session.get('current_students', 0)
                                print(f"   {i+1}. {session.get('subject')} ({session.get('session_type')})")
                                print(f"      Price: R{session.get('price')} | Available: {available}")
                    elif isinstance(data, dict):
                        print(f"   Response: {json.dumps(data, indent=2)[:200]}...")
                except:
                    print(f"   Could not parse response")
    
    def test_booking_flow(self):
        """Test complete booking flow"""
        self.print_header("BOOKING FLOW TEST")
        
        # Step 1: Get available sessions
        success, response = self.test_api_endpoint("/api/v1/sessions/available")
        if not success or not response:
            self.print_error("Cannot get sessions")
            return
        
        try:
            sessions = response.json()
            if not isinstance(sessions, list) or len(sessions) == 0:
                self.print_error("No sessions available")
                return
            
            # Find a session with availability
            available_session = None
            for session in sessions:
                available = session.get('max_students', 0) - session.get('current_students', 0)
                if available > 0 and session.get('session_type') == 'group':
                    available_session = session
                    break
            
            if not available_session:
                self.print_error("No available group sessions found")
                return
            
            print(f"\n📅 Selected session:")
            print(f"   Subject: {available_session.get('subject')}")
            print(f"   Grade: {available_session.get('grade')}")
            print(f"   Time: {available_session.get('start_time')}")
            print(f"   Price: R{available_session.get('price')}")
            print(f"   Available spots: {available_session.get('max_students') - available_session.get('current_students')}")
            
            # Step 2: Create booking
            booking_data = {
                "session_id": available_session.get('id'),
                "student_name": "Test Student",
                "student_email": "test@email.com",
                "student_phone": "0123456789",
                "student_grade": available_session.get('grade'),
                "notes": "Test booking from frontend tester"
            }
            
            success, booking_response = self.test_api_endpoint(
                "/api/v1/bookings",
                method="POST",
                data=booking_data,
                expected_status=201
            )
            
            if success and booking_response:
                try:
                    booking = booking_response.json()
                    print(f"\n✅ Booking created successfully!")
                    print(f"   Booking ID: {booking.get('id')}")
                    print(f"   Status: {booking.get('status', 'N/A')}")
                    print(f"   Student: {booking.get('student_name')}")
                    
                    # Verify booking in database
                    conn = sqlite3.connect('tutoring.db')
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM bookings WHERE student_email = ?", ("test@email.com",))
                    count = cursor.fetchone()[0]
                    conn.close()
                    
                    if count > 0:
                        self.print_success(f"Booking verified in database")
                    else:
                        self.print_error("Booking not found in database")
                        
                except:
                    self.print_error("Could not parse booking response")
                    
        except:
            self.print_error("Could not process sessions")
    
    def test_responsive_design(self):
        """Check for responsive design elements"""
        self.print_header("RESPONSIVE DESIGN CHECK")
        
        # We'll check common responsive patterns
        print("Checking for responsive design indicators...")
        
        # Try to get HTML page (if exists)
        success, response = self.test_api_endpoint("/")
        if success and response:
            html = response.text.lower()
            
            checks = {
                "viewport": "viewport" in html,
                "responsive": "responsive" in html or "@media" in html,
                "bootstrap": "bootstrap" in html,
                "flexbox": "flex" in html,
                "grid": "grid" in html
            }
            
            for check, found in checks.items():
                if found:
                    self.print_success(f"Found {check}")
                else:
                    self.print_info(f"No {check} detected")
        else:
            self.print_info("No HTML page found at / (API-only server)")
    
    def generate_test_report(self):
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
        
        # Show response times
        if self.results:
            avg_time = sum(r['response_time'] for r in self.results) / len(self.results)
            print(f"\n⚡ Performance:")
            print(f"   Average response time: {avg_time:.2f}s")
            
            slow = [r for r in self.results if r['response_time'] > 1.0]
            if slow:
                print(f"   Slow endpoints (>1s): {len(slow)}")
                for r in slow[:3]:
                    print(f"     • {r['endpoint']}: {r['response_time']:.2f}s")
        
        # Save detailed report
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
        
        filename = f"fastapi_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        self.print_success(f"Detailed report saved to: {filename}")
    
    def open_in_browser(self):
        """Open API docs in browser"""
        url = f"{self.base_url}/docs"
        self.print_info(f"Opening API documentation: {url}")
        webbrowser.open(url)
    
    def run_comprehensive_test(self):
        """Run all tests"""
        print("🚀 COMPREHENSIVE FRONTEND TEST")
        print("Amanda Motaung Tutoring System")
        print("="*60)
        
        self.check_system_health()
        self.test_business_rules()
        self.test_frontend_pages()
        self.test_booking_flow()
        self.test_responsive_design()
        self.generate_test_report()
        
        print("\n" + "="*60)
        print("🎯 TESTING COMPLETE!")
        print("="*60)
        
        # Summary
        total = len(self.results)
        passed = sum(1 for r in self.results if r['success'])
        
        if passed == total:
            print("\n🎉 All tests passed! Your system is working correctly.")
        else:
            print(f"\n⚠️  {total - passed} tests failed. Check the errors above.")
    
    def interactive_menu(self):
        """Interactive testing menu"""
        while True:
            print(f"\n{'='*60}")
            print(" FRONTEND TESTING MENU")
            print(" Amanda Motaung Tutoring System")
            print(f"{'='*60}")
            print("1. Run Comprehensive Test")
            print("2. Check System Health")
            print("3. Test Business Rules")
            print("4. Test API Endpoints")
            print("5. Test Booking Flow")
            print("6. Check Responsive Design")
            print("7. Generate Report")
            print("8. Open API Docs in Browser")
            print("9. Exit")
            print(f"{'='*60}")
            
            choice = input("\nSelect option (1-9): ").strip()
            
            if choice == '1':
                self.run_comprehensive_test()
                
            elif choice == '2':
                self.check_system_health()
                
            elif choice == '3':
                self.test_business_rules()
                
            elif choice == '4':
                self.test_frontend_pages()
                
            elif choice == '5':
                self.test_booking_flow()
                
            elif choice == '6':
                self.test_responsive_design()
                
            elif choice == '7':
                self.generate_test_report()
                
            elif choice == '8':
                self.open_in_browser()
                
            elif choice == '9':
                print("\nGoodbye! 👋")
                break
                
            else:
                print("Invalid option. Please try again.")
            
            input("\nPress Enter to continue...")

def main():
    print("🎓 Amanda Motaung Tutoring - Frontend Tester")
    print("="*60)
    
    # Check if FastAPI is running
    try:
        response = requests.get("http://localhost:8000/api/v1/health", timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI server detected on port 8000")
            base_url = "http://localhost:8000"
        else:
            print("⚠️  FastAPI responded with non-200 status")
            base_url = input("Enter FastAPI URL (default: http://localhost:8000): ").strip()
            base_url = base_url if base_url else "http://localhost:8000"
    except:
        print("❌ Cannot connect to FastAPI server")
        print("\nMake sure your FastAPI server is running:")
        print("  uvicorn main:app --reload")
        print("  or")
        print("  python -m uvicorn main:app --reload")
        
        base_url = input("\nEnter FastAPI URL (or press Enter to exit): ").strip()
        if not base_url:
            return
        if not base_url.startswith("http"):
            base_url = f"http://{base_url}"
    
    # Check database
    try:
        conn = sqlite3.connect('tutoring.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sessions")
        count = cursor.fetchone()[0]
        conn.close()
        
        if count == 0:
            print("\n⚠️  Database is empty!")
            print("Run: python populate_data_fixed.py to add sample data")
            return
    except:
        print("❌ Cannot access database")
        return
    
    tester = FastAPIFrontendTester(base_url)
    tester.interactive_menu()

if __name__ == "__main__":
    main()