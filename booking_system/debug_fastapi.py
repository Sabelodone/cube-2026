"""
Debug and fix FastAPI issues
"""
import sqlite3
import requests
import json
from datetime import datetime

def check_fastapi_structure():
    """Check what endpoints actually exist"""
    print("🔍 Checking FastAPI Structure")
    print("="*60)
    
    base_url = "http://localhost:8000"
    
    # Check OpenAPI docs
    try:
        response = requests.get(f"{base_url}/openapi.json", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ OpenAPI schema found")
            
            # List all endpoints
            print("\n📋 Available endpoints:")
            paths = data.get('paths', {})
            for path, methods in paths.items():
                print(f"  {path}: {list(methods.keys())}")
            
            # Check for our needed endpoints
            needed = ['/api/v1/health', '/api/v1/sessions/available', '/api/v1/bookings']
            print("\n🔎 Looking for required endpoints:")
            for endpoint in needed:
                if endpoint in paths:
                    print(f"  ✅ {endpoint} - Found")
                else:
                    print(f"  ❌ {endpoint} - Not found")
            
            return paths
        else:
            print(f"❌ OpenAPI returned {response.status_code}")
    except Exception as e:
        print(f"❌ Cannot get OpenAPI: {e}")
    
    return None

def check_database_connection():
    """Check database connection from Python (not via FastAPI)"""
    print("\n" + "="*60)
    print("🔧 Checking Database Connection")
    
    try:
        conn = sqlite3.connect('tutoring.db')
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        print("✅ Database connection successful")
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"✅ Found {len(tables)} tables: {[t[0] for t in tables]}")
        
        # Check sessions data
        cursor.execute("SELECT COUNT(*) FROM sessions")
        session_count = cursor.fetchone()[0]
        print(f"✅ Sessions in DB: {session_count}")
        
        # Try the query that might fail in FastAPI
        print("\n🔍 Testing problematic query...")
        cursor.execute("""
            SELECT id, subject, grade, start_time, tutor_name, 
                   price, session_type, max_students, current_students,
                   is_active
            FROM sessions 
            WHERE is_active = 1
            ORDER BY start_time
        """)
        
        sessions = cursor.fetchall()
        print(f"✅ Query executed successfully, found {len(sessions)} active sessions")
        
        if sessions:
            print("\n📅 Sample session data:")
            for session in sessions[:2]:
                print(f"  ID: {session[0]}, Subject: {session[1]}, Grade: {session[2]}")
        
        conn.close()
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_endpoint_directly():
    """Test endpoint with different parameters"""
    print("\n" + "="*60)
    print("🧪 Testing Endpoint Directly")
    
    base_url = "http://localhost:8000"
    
    # Try without query params first
    print("\n1. Testing /api/v1/sessions/available without params:")
    try:
        response = requests.get(f"{base_url}/api/v1/sessions/available", timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 500:
            print("   ❌ 500 Internal Server Error")
            print(f"   Response: {response.text[:500]}")
            
            # Try to parse error
            try:
                error_data = response.json()
                print(f"   Error details: {json.dumps(error_data, indent=2)[:300]}")
            except:
                print(f"   Raw error: {response.text[:300]}")
        else:
            print(f"   Response: {response.text[:200]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Try with session_type param
    print("\n2. Testing with session_type='group':")
    try:
        response = requests.get(
            f"{base_url}/api/v1/sessions/available",
            params={'session_type': 'group'},
            timeout=10
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

def check_fastapi_logs():
    """Give instructions to check FastAPI logs"""
    print("\n" + "="*60)
    print("📋 Checking FastAPI Logs")
    
    print("""
To see FastAPI errors, check your terminal where you ran:
  uvicorn main:app --reload

Common issues:
1. Import errors in your FastAPI code
2. Database connection issues
3. SQL query syntax errors
4. Missing dependencies

Look for error messages like:
  • "No module named ..."
  • "sqlite3.OperationalError"
  • "AttributeError"
  • "TypeError"
""")

def create_health_endpoint_fix():
    """Create fix for missing health endpoint"""
    print("\n" + "="*60)
    print("⚡ Creating Health Endpoint Fix")
    
    fix_code = '''
from fastapi import FastAPI
from datetime import datetime
import sqlite3

app = FastAPI()

# Add health endpoint
@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        conn = sqlite3.connect('tutoring.db')
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        conn.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat(),
            "service": "Amanda Motaung Tutoring API"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
'''
    
    print("Add this code to your main.py or app.py:")
    print("-" * 60)
    print(fix_code)
    print("-" * 60)
    
    with open('health_endpoint_fix.py', 'w') as f:
        f.write(fix_code)
    
    print("✅ Fix saved to: health_endpoint_fix.py")

def create_sessions_endpoint_fix():
    """Create fix for sessions endpoint"""
    print("\n" + "="*60)
    print("⚡ Creating Sessions Endpoint Fix")
    
    fix_code = '''
from fastapi import FastAPI, Query, HTTPException
from datetime import datetime
import sqlite3
from typing import Optional, List
from pydantic import BaseModel

app = FastAPI()

# Session model
class Session(BaseModel):
    id: int
    subject: str
    grade: int
    start_time: str
    tutor_name: str
    price: float
    session_type: str
    max_students: int
    current_students: int
    is_active: bool

@app.get("/api/v1/sessions/available", response_model=List[Session])
async def get_available_sessions(
    session_type: Optional[str] = Query(None, description="Filter by session type (group/private)")
):
    """Get available tutoring sessions"""
    try:
        conn = sqlite3.connect('tutoring.db')
        conn.row_factory = sqlite3.Row  # This allows .keys() access
        cursor = conn.cursor()
        
        # Build query
        query = """
            SELECT id, subject, grade, start_time, tutor_name, 
                   price, session_type, max_students, current_students, is_active
            FROM sessions 
            WHERE is_active = 1
        """
        
        params = []
        
        if session_type:
            query += " AND session_type = ?"
            params.append(session_type)
        
        query += " ORDER BY start_time"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        sessions = []
        for row in rows:
            session = dict(row)
            # Convert datetime to string if needed
            if isinstance(session.get('start_time'), datetime):
                session['start_time'] = session['start_time'].isoformat()
            sessions.append(session)
        
        conn.close()
        return sessions
        
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
'''
    
    print("Add this code to fix the sessions endpoint:")
    print("-" * 60)
    print(fix_code)
    print("-" * 60)
    
    with open('sessions_endpoint_fix.py', 'w') as f:
        f.write(fix_code)
    
    print("✅ Fix saved to: sessions_endpoint_fix.py")

def quick_test_fixes():
    """Test if fixes work"""
    print("\n" + "="*60)
    print("🧪 Quick Test After Fixes")
    
    base_url = "http://localhost:8000"
    
    # Test health endpoint
    print("\n1. Testing /api/v1/health:")
    try:
        response = requests.get(f"{base_url}/api/v1/health", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Response: {response.json()}")
        else:
            print(f"   Response: {response.text[:200]}")
    except:
        print("   ❌ Endpoint not found or error")
    
    # Test sessions endpoint
    print("\n2. Testing /api/v1/sessions/available:")
    try:
        response = requests.get(f"{base_url}/api/v1/sessions/available", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print(f"   ✅ Found {len(data)} sessions")
            else:
                print(f"   Response: {data}")
        elif response.status_code == 500:
            print(f"   ❌ Server error: {response.text[:200]}")
    except:
        print("   ❌ Endpoint not found or error")

def generate_diagnostic_report():
    """Generate comprehensive diagnostic report"""
    print("\n" + "="*60)
    print("📊 DIAGNOSTIC REPORT")
    print("="*60)
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    report = {
        "timestamp": timestamp,
        "issues": [],
        "suggestions": [],
        "status": "unknown"
    }
    
    # Check FastAPI
    try:
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            report["fastapi_status"] = "running"
        else:
            report["fastapi_status"] = f"unexpected_status_{response.status_code}"
            report["issues"].append(f"FastAPI docs returned {response.status_code}")
    except:
        report["fastapi_status"] = "not_running"
        report["issues"].append("FastAPI server not reachable")
    
    # Check database
    try:
        conn = sqlite3.connect('tutoring.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sessions")
        count = cursor.fetchone()[0]
        report["database_status"] = "connected"
        report["session_count"] = count
        conn.close()
    except Exception as e:
        report["database_status"] = f"error: {str(e)}"
        report["issues"].append(f"Database error: {e}")
    
    # Check endpoints
    endpoints = ["/api/v1/health", "/api/v1/sessions/available"]
    report["endpoints"] = {}
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"http://localhost:8000{endpoint}", timeout=5)
            report["endpoints"][endpoint] = {
                "status": response.status_code,
                "working": response.status_code == 200
            }
            
            if response.status_code != 200:
                report["issues"].append(f"Endpoint {endpoint} returned {response.status_code}")
        except:
            report["endpoints"][endpoint] = {"status": "error", "working": False}
            report["issues"].append(f"Endpoint {endpoint} not reachable")
    
    # Generate suggestions
    if "FastAPI server not reachable" in report.get("issues", []):
        report["suggestions"].append("Start FastAPI: uvicorn main:app --reload")
    
    if any("Endpoint /api/v1/" in issue for issue in report.get("issues", [])):
        report["suggestions"].append("Add missing endpoints using the fix files")
    
    if report.get("session_count", 0) == 0:
        report["suggestions"].append("Populate database: python populate_data_fixed.py")
    
    # Print report
    print(f"\n📅 Report generated: {timestamp}")
    print(f"\n🔧 Status Summary:")
    print(f"   FastAPI: {report.get('fastapi_status', 'unknown')}")
    print(f"   Database: {report.get('database_status', 'unknown')}")
    print(f"   Sessions in DB: {report.get('session_count', 0)}")
    
    print(f"\n🔌 Endpoint Status:")
    for endpoint, info in report.get("endpoints", {}).items():
        status = "✅" if info.get("working") else "❌"
        print(f"   {status} {endpoint}: {info.get('status', 'N/A')}")
    
    if report.get("issues"):
        print(f"\n🚨 Issues Found ({len(report['issues'])}):")
        for issue in report["issues"][:5]:  # Show first 5
            print(f"   • {issue}")
    
    if report.get("suggestions"):
        print(f"\n💡 Suggestions ({len(report['suggestions'])}):")
        for suggestion in report["suggestions"]:
            print(f"   • {suggestion}")
    
    # Save report
    filename = f"diagnostic_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n✅ Full report saved to: {filename}")
    
    return report

def main():
    print("🔧 FastAPI Debug & Fix Tool")
    print("="*60)
    
    print("""
This tool will help you debug and fix your FastAPI issues.
Your current problems:
1. /api/v1/health - 404 Not Found
2. /api/v1/sessions/available - 500 Internal Server Error
3. Slow response times (>2 seconds)
""")
    
    while True:
        print(f"\n{'='*60}")
        print(" DEBUG & FIX MENU")
        print(f"{'='*60}")
        print("1. Check FastAPI Structure")
        print("2. Check Database Connection")
        print("3. Test Problematic Endpoint")
        print("4. Check FastAPI Logs Instructions")
        print("5. Create Health Endpoint Fix")
        print("6. Create Sessions Endpoint Fix")
        print("7. Test Fixes")
        print("8. Generate Diagnostic Report")
        print("9. Exit")
        print(f"{'='*60}")
        
        choice = input("\nSelect option (1-9): ").strip()
        
        if choice == '1':
            check_fastapi_structure()
            
        elif choice == '2':
            check_database_connection()
            
        elif choice == '3':
            test_endpoint_directly()
            
        elif choice == '4':
            check_fastapi_logs()
            
        elif choice == '5':
            create_health_endpoint_fix()
            
        elif choice == '6':
            create_sessions_endpoint_fix()
            
        elif choice == '7':
            quick_test_fixes()
            
        elif choice == '8':
            generate_diagnostic_report()
            
        elif choice == '9':
            print("\nGoodbye! Remember to restart FastAPI after making changes.")
            break
            
        else:
            print("Invalid option")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()