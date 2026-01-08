import requests
import time
import json
import os
from datetime import datetime, timedelta
import webbrowser
import sqlite3

class FrontendTester:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        
    def print_header(self, text):
        print(f"\n{'='*60}")
        print(f"{text}")
        print(f"{'='*60}")
    
    def print_success(self, text):
        print(f"[SUCCESS] {text}")
    
    def print_error(self, text):
        print(f"[ERROR] {text}")
    
    def print_warning(self, text):
        print(f"[WARNING] {text}")
    
    def print_info(self, text):
        print(f"[INFO] {text}")
    
    def test_endpoint(self, endpoint, method="GET", data=None, expected_status=200):
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                response = self.session.get(url, timeout=10)
            elif method == "POST":
                response = self.session.post(url, json=data, timeout=10)
            elif method == "PUT":
                response = self.session.put(url, json=data, timeout=10)
            elif method == "DELETE":
                response = self.session.delete(url, timeout=10)
            else:
                return False, f"Unsupported method: {method}"
            
            success = response.status_code == expected_status
            result = {
                "endpoint": endpoint,
                "method": method,
                "status_code": response.status_code,
                "expected": expected_status,
                "success": success,
                "response_time": response.elapsed.total_seconds(),
                "url": url
            }
            
            self.test_results.append(result)
            
            if success:
                self.print_success(f"{method} {endpoint} - {response.status_code} (Expected: {expected_status})")
                if len(response.text) < 500:
                    print(f"   Response preview: {response.text[:200]}...")
            else:
                self.print_error(f"{method} {endpoint} - {response.status_code} (Expected: {expected_status})")
                if response.text:
                    print(f"   Response: {response.text[:500]}")
            
            return success, response
            
        except requests.exceptions.ConnectionError:
            self.print_error(f"Cannot connect to {url}")
            return False, None
        except requests.exceptions.Timeout:
            self.print_error(f"Timeout connecting to {url}")
            return False, None
        except Exception as e:
            self.print_error(f"Error testing {url}: {str(e)}")
            return False, None
    
    def run_basic_tests(self):
        self.print_header("RUNNING BASIC FRONTEND TESTS")
        
        success, response = self.test_endpoint("/", expected_status=200)
        
        endpoints_to_test = [
            ("/sessions", "GET", 200),
            ("/bookings", "GET", 200),
            ("/api/sessions", "GET", 200),
            ("/api/bookings", "GET", 200),
            ("/login", "GET", 200),
            ("/register", "GET", 200),
            ("/about", "GET", 200),
            ("/contact", "GET", 200),
        ]
        
        for endpoint, method, expected in endpoints_to_test:
            self.test_endpoint(endpoint, method, expected_status=expected)
        
        return any(r["success"] for r in self.test_results)
    
    def test_session_creation(self):
        self.print_header("TESTING SESSION CREATION")
        
        session_data = {
            "subject": "Test Mathematics",
            "grade": "Grade 10",
            "start_time": (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'),
            "tutor_name": "Test Tutor",
            "price": 49.99,
            "session_type": "group",
            "max_students": 15,
            "is_active": True
        }
        
        success, response = self.test_endpoint(
            "/api/sessions", 
            method="POST", 
            data=session_data,
            expected_status=201
        )
        
        if success and response:
            try:
                created_session = response.json()
                self.print_success(f"Session created with ID: {created_session.get('id', 'Unknown')}")
                return created_session.get('id')
            except:
                self.print_warning("Could not parse session creation response")
        
        return None
    
    def test_booking_creation(self, session_id):
        self.print_header("TESTING BOOKING CREATION")
        
        if not session_id:
            self.print_warning("No session ID provided for booking test")
            return None
        
        booking_data = {
            "session_id": session_id,
            "student_name": "Test Student",
            "student_email": "test@student.com",
            "student_phone": "123-456-7890",
            "amount": 49.99,
            "currency": "USD",
            "booking_status": "pending",
            "payment_status": "unpaid"
        }
        
        success, response = self.test_endpoint(
            "/api/bookings",
            method="POST",
            data=booking_data,
            expected_status=201
        )
        
        if success and response:
            try:
                created_booking = response.json()
                self.print_success(f"Booking created with ID: {created_booking.get('id', 'Unknown')}")
                return created_booking.get('id')
            except:
                self.print_warning("Could not parse booking creation response")
        
        return None
    
    def test_form_submissions(self):
        self.print_header("TESTING FORM SUBMISSIONS")
        
        contact_data = {
            "name": "Test User",
            "email": "test@example.com",
            "message": "This is a test message from the frontend tester."
        }
        
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        form_data = "&".join([f"{k}={v}" for k, v in contact_data.items()])
        
        try:
            response = self.session.post(
                f"{self.base_url}/contact",
                data=form_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code in [200, 201, 302]:
                self.print_success(f"Contact form submitted - Status: {response.status_code}")
            else:
                self.print_warning(f"Contact form returned unexpected status: {response.status_code}")
                
        except Exception as e:
            self.print_error(f"Contact form error: {e}")
    
    def test_search_functionality(self):
        self.print_header("TESTING SEARCH FUNCTIONALITY")
        
        search_tests = [
            ("/sessions?subject=math", "Math subject search"),
            ("/sessions?tutor=Smith", "Tutor name search"),
            ("/sessions?grade=10", "Grade level search"),
            ("/api/sessions?available=true", "Available sessions API"),
        ]
        
        for endpoint, description in search_tests:
            success, response = self.test_endpoint(endpoint, expected_status=200)
            if success and response:
                try:
                    data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                    if isinstance(data, list):
                        self.print_info(f"{description}: Found {len(data)} results")
                    elif isinstance(data, dict) and 'items' in data:
                        self.print_info(f"{description}: Found {len(data['items'])} results")
                except:
                    pass
    
    def test_responsive_design(self):
        self.print_header("CHECKING RESPONSIVE DESIGN")
        
        user_agents = {
            "Desktop": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mobile": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15",
            "Tablet": "Mozilla/5.0 (iPad; CPU OS 14_0 like Mac OS X) AppleWebKit/605.1.15"
        }
        
        for device, user_agent in user_agents.items():
            try:
                headers = {'User-Agent': user_agent}
                response = self.session.get(f"{self.base_url}/", headers=headers, timeout=10)
                
                html = response.text.lower()
                has_viewport = 'viewport' in html
                
                if has_viewport:
                    self.print_success(f"{device}: Viewport meta tag found")
                else:
                    self.print_warning(f"{device}: No viewport meta tag found")
                    
            except Exception as e:
                self.print_error(f"{device} test failed: {e}")
    
    def test_performance(self, endpoint="/"):
        self.print_header(f"PERFORMANCE TEST: {endpoint}")
        
        times = []
        url = f"{self.base_url}{endpoint}"
        
        for i in range(3):
            try:
                start_time = time.time()
                response = self.session.get(url, timeout=10)
                load_time = time.time() - start_time
                times.append(load_time)
                
                print(f"  Attempt {i+1}: {load_time:.2f} seconds")
                
                if i == 0:
                    content_length = len(response.content)
                    if content_length > 1024 * 1024:
                        self.print_warning(f"Page size: {content_length/1024/1024:.1f}MB (consider optimizing)")
                    else:
                        self.print_info(f"Page size: {content_length/1024:.1f}KB")
                        
            except Exception as e:
                self.print_error(f"Performance test attempt {i+1} failed: {e}")
        
        if times:
            avg_time = sum(times) / len(times)
            if avg_time < 1:
                self.print_success(f"Average load time: {avg_time:.2f} seconds (Good)")
            elif avg_time < 3:
                self.print_warning(f"Average load time: {avg_time:.2f} seconds (Acceptable)")
            else:
                self.print_error(f"Average load time: {avg_time:.2f} seconds (Slow)")
    
    def generate_report(self):
        self.print_header("TEST REPORT SUMMARY")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"\nOverall Results:")
        print(f"  Total Tests: {total_tests}")
        print(f"  Passed: {passed_tests}")
        print(f"  Failed: {failed_tests}")
        print(f"  Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        slow_endpoints = [r for r in self.test_results if r["response_time"] > 1]
        if slow_endpoints:
            print(f"\nSlow Endpoints (>1s):")
            for r in slow_endpoints[:3]:
                print(f"  {r['endpoint']}: {r['response_time']:.2f}s")
        
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "base_url": self.base_url,
            "summary": {
                "total": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "success_rate": passed_tests/total_tests*100
            },
            "details": self.test_results
        }
        
        filename = f"frontend_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        self.print_success(f"Detailed report saved to: {filename}")
        
        return failed_tests == 0
    
    def open_in_browser(self, path="/"):
        url = f"{self.base_url}{path}"
        self.print_info(f"Opening {url} in browser...")
        webbrowser.open(url)

def check_flask_app():
    import subprocess
    import socket
    
    print(f"\nChecking Flask application...")
    
    # Try to connect to port 5000
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5000))
    sock.close()
    
    if result == 0:
        print("Flask app detected on port 5000")
        return True
    else:
        print("Flask app not detected on port 5000")
        print("Please start your Flask application first:")
        print("  On Windows: flask run")
        print("  Or: python app.py")
        print("  Or: python -m flask run")
        return False

def main():
    print(f"{'='*60}")
    print("FRONTEND TESTING TOOL")
    print("Tutoring Booking System")
    print(f"{'='*60}")
    
    if not check_flask_app():
        response = input("\nDo you want to try testing anyway? (y/n): ").lower()
        if response != 'y':
            return
    
    default_url = "http://localhost:5000"
    custom_url = input(f"\nEnter base URL (press Enter for {default_url}): ").strip()
    base_url = custom_url if custom_url else default_url
    
    tester = FrontendTester(base_url)
    
    while True:
        print(f"\n{'='*60}")
        print("TESTING OPTIONS")
        print(f"{'='*60}")
        print("1. Run All Tests")
        print("2. Basic Connectivity Tests")
        print("3. Test Session Creation")
        print("4. Test Booking Creation")
        print("5. Test Form Submissions")
        print("6. Test Search Functionality")
        print("7. Test Responsive Design")
        print("8. Test Performance")
        print("9. Open in Browser")
        print("10. Generate Report")
        print("11. Check Database Status")
        print("12. Exit")
        print(f"{'='*60}")
        
        choice = input(f"\nSelect option (1-12): ").strip()
        
        if choice == '1':
            tester.run_basic_tests()
            session_id = tester.test_session_creation()
            if session_id:
                tester.test_booking_creation(session_id)
            tester.test_form_submissions()
            tester.test_search_functionality()
            tester.test_responsive_design()
            tester.test_performance()
            tester.generate_report()
            
        elif choice == '2':
            tester.run_basic_tests()
            
        elif choice == '3':
            session_id = tester.test_session_creation()
            if session_id:
                print(f"\nCreated session ID: {session_id}")
                
        elif choice == '4':
            session_id = input("Enter session ID to book: ").strip()
            if session_id.isdigit():
                tester.test_booking_creation(int(session_id))
            else:
                print("Please enter a valid session ID")
                
        elif choice == '5':
            tester.test_form_submissions()
            
        elif choice == '6':
            tester.test_search_functionality()
            
        elif choice == '7':
            tester.test_responsive_design()
            
        elif choice == '8':
            endpoint = input("Enter endpoint to test (default: /): ").strip()
            tester.test_performance(endpoint if endpoint else "/")
            
        elif choice == '9':
            path = input("Enter path to open (default: /): ").strip()
            tester.open_in_browser(path if path else "/")
            
        elif choice == '10':
            tester.generate_report()
            
        elif choice == '11':
            try:
                conn = sqlite3.connect('tutoring.db')
                cursor = conn.cursor()
                
                cursor.execute("SELECT COUNT(*) FROM sessions")
                sessions = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM bookings")
                bookings = cursor.fetchone()[0]
                
                print(f"\nDatabase Status:")
                print(f"  Sessions: {sessions}")
                print(f"  Bookings: {bookings}")
                
                cursor.execute("SELECT subject, start_time FROM sessions ORDER BY start_time DESC LIMIT 3")
                print(f"\nUpcoming Sessions:")
                for row in cursor.fetchall():
                    print(f"  {row[0]} at {row[1][:16]}")
                
                conn.close()
                
            except Exception as e:
                print(f"Database error: {e}")
                
        elif choice == '12':
            print(f"\nTesting complete. Goodbye!")
            break
            
        else:
            print(f"Invalid option. Please try again.")
        
        input(f"\nPress Enter to continue...")

if __name__ == "__main__":
    main()