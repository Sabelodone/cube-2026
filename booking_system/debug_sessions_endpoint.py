"""
Debug and fix the /api/v1/sessions/available 500 error
"""
import sqlite3
import requests
import json
from datetime import datetime

def check_sessions_query():
    """Check what's wrong with the sessions query"""
    print("🔍 DEBUGGING /api/v1/sessions/available 500 ERROR")
    print("="*60)
    
    # First, let's see what's in the database
    print("\n1. Checking database sessions table...")
    
    try:
        conn = sqlite3.connect('tutoring.db')
        cursor = conn.cursor()
        
        # Get table structure
        cursor.execute("PRAGMA table_info(sessions)")
        columns = cursor.fetchall()
        
        print("📋 Sessions table columns:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        # Try the exact query your FastAPI might be using
        print("\n2. Testing the likely query...")
        
        query = """
            SELECT id, subject, grade, start_time, tutor_name, 
                   price, session_type, max_students, current_students, is_active
            FROM sessions 
            WHERE is_active = 1
            ORDER BY start_time
        """
        
        try:
            cursor.execute(query)
            sessions = cursor.fetchall()
            print(f"✅ Query executed successfully!")
            print(f"✅ Found {len(sessions)} active sessions")
            
            if sessions:
                print("\n📅 First session data:")
                session = sessions[0]
                for i, col in enumerate(columns):
                    col_name = col[1]
                    value = session[i]
                    print(f"  {col_name}: {value} (type: {type(value).__name__})")
            
        except sqlite3.Error as e:
            print(f"❌ SQL query error: {e}")
            
            # Try individual column queries
            print("\n3. Testing individual columns...")
            test_queries = [
                "SELECT id FROM sessions WHERE is_active = 1",
                "SELECT subject FROM sessions WHERE is_active = 1",
                "SELECT grade FROM sessions WHERE is_active = 1",
                "SELECT start_time FROM sessions WHERE is_active = 1",
            ]
            
            for test_query in test_queries:
                try:
                    cursor.execute(test_query)
                    results = cursor.fetchall()
                    print(f"✅ {test_query}: Found {len(results)} results")
                except sqlite3.Error as e:
                    print(f"❌ {test_query}: {e}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Database connection error: {e}")

def test_api_directly():
    """Test the API endpoint with error handling"""
    print("\n" + "="*60)
    print("🧪 Testing API endpoint directly...")
    
    base_url = "http://localhost:8000"
    
    try:
        response = requests.get(f"{base_url}/api/v1/sessions/available", timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 500:
            print("❌ 500 Internal Server Error")
            
            # Try to get error details from response
            try:
                error_data = response.json()
                print(f"Error JSON: {json.dumps(error_data, indent=2)}")
                
                # Check for specific error types
                detail = error_data.get('detail', '')
                if 'grade' in str(detail).lower():
                    print("\n⚠️  Issue might be with 'grade' column type mismatch")
                elif 'column' in str(detail).lower():
                    print("\n⚠️  Issue might be with missing column")
                elif 'sql' in str(detail).lower():
                    print("\n⚠️  Issue might be with SQL query syntax")
                    
            except:
                print(f"Raw error: {response.text[:500]}")
        else:
            print(f"Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ Request error: {e}")

def check_fastapi_error_logs():
    """Instructions to check FastAPI error logs"""
    print("\n" + "="*60)
    print("📋 How to check FastAPI error logs:")
    print("="*60)
    
    print("""
1. Look at your terminal where you ran:
   uvicorn main:app --reload

2. You should see error messages like:
   ERROR:    Exception in ASGI application
   Traceback (most recent call last):
   ...
   
3. Common causes of 500 errors:

   A. DATABASE COLUMN TYPE MISMATCH:
      - Your 'grade' column is INTEGER in database
      - But FastAPI might be expecting string
      - Fix: Change grade to TEXT or handle conversion

   B. MISSING COLUMNS:
      - Your query selects columns that don't exist
      - Check column names match exactly

   C. DATABASE CONNECTION:
      - Cannot connect to tutoring.db
      - File permissions or path issues

   D. SQL SYNTAX ERROR:
      - Typo in SQL query
      - Missing table or column
""")

def create_fix_for_grade_issue():
    """Create fix if grade is the issue"""
    print("\n" + "="*60)
    print("⚡ Creating fix for grade column issue")
    
    fix_code = '''
# If your 'grade' column is INTEGER but you want string output:
# Option 1: Modify your FastAPI endpoint to convert grade to string

@app.get("/api/v1/sessions/available")
async def get_available_sessions(session_type: Optional[str] = None):
    conn = sqlite3.connect('tutoring.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = """
        SELECT id, subject, CAST(grade AS TEXT) as grade, 
               start_time, tutor_name, price, session_type, 
               max_students, current_students, is_active
        FROM sessions 
        WHERE is_active = 1
    """
    
    # OR Option 2: Handle in Python after query
    cursor.execute(query)
    rows = cursor.fetchall()
    
    sessions = []
    for row in rows:
        session = dict(row)
        # Convert grade to string if needed
        if isinstance(session.get('grade'), int):
            session['grade'] = f"Grade {session['grade']}"
        sessions.append(session)
    
    conn.close()
    return sessions
'''
    
    print("If the error is about 'grade' column type, use this fix:")
    print("-" * 60)
    print(fix_code)
    print("-" * 60)
    
    with open('grade_fix.py', 'w') as f:
        f.write(fix_code)
    
    print("✅ Fix saved to: grade_fix.py")

def create_quick_fix_endpoint():
    """Create a simple working endpoint"""
    print("\n" + "="*60)
    print("🔧 Creating quick fix endpoint")
    
    fix_code = '''
from fastapi import FastAPI, HTTPException
import sqlite3

app = FastAPI()

@app.get("/api/v1/sessions/available-fixed")
async def get_sessions_fixed():
    """Fixed version of sessions endpoint"""
    try:
        conn = sqlite3.connect('tutoring.db')
        conn.row_factory = sqlite3.Row  # This is important!
        cursor = conn.cursor()
        
        # Simple query that should work
        cursor.execute("""
            SELECT 
                id,
                subject,
                grade,
                start_time,
                tutor_name,
                price,
                session_type,
                max_students,
                current_students,
                is_active
            FROM sessions 
            WHERE is_active = 1
            ORDER BY start_time
        """)
        
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        sessions = []
        for row in rows:
            session = dict(row)
            # Ensure grade is string
            if isinstance(session.get('grade'), int):
                session['grade'] = str(session['grade'])
            sessions.append(session)
        
        conn.close()
        return sessions
        
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
'''
    
    print("Add this to your FastAPI app as a temporary fix:")
    print("-" * 60)
    print(fix_code)
    print("-" * 60)
    
    with open('quick_fix_endpoint.py', 'w') as f:
        f.write(fix_code)
    
    print("✅ Fix saved to: quick_fix_endpoint.py")
    
    # Test the fix
    print("\n🧪 Testing the fixed endpoint...")
    
    base_url = "http://localhost:8000"
    try:
        response = requests.get(f"{base_url}/api/v1/sessions/available-fixed", timeout=5)
        if response.status_code == 404:
            print("⚠️  Endpoint doesn't exist yet - add the fix to your FastAPI code")
        else:
            print(f"Response: {response.status_code}")
    except:
        print("Cannot test - endpoint not added yet")

def main():
    print("🔧 Debug Tool for /api/v1/sessions/available 500 Error")
    print("="*60)
    
    print("""
Your API has a 500 Internal Server Error on:
  GET /api/v1/sessions/available

This debug tool will help you find and fix it.
""")
    
    while True:
        print(f"\n{'='*60}")
        print(" DEBUG MENU")
        print(f"{'='*60}")
        print("1. Check Database Query")
        print("2. Test API Endpoint")
        print("3. Check FastAPI Error Logs")
        print("4. Create Grade Column Fix")
        print("5. Create Quick Fix Endpoint")
        print("6. Run All Checks")
        print("7. Exit")
        print(f"{'='*60}")
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            check_sessions_query()
            
        elif choice == '2':
            test_api_directly()
            
        elif choice == '3':
            check_fastapi_error_logs()
            
        elif choice == '4':
            create_fix_for_grade_issue()
            
        elif choice == '5':
            create_quick_fix_endpoint()
            
        elif choice == '6':
            check_sessions_query()
            test_api_directly()
            check_fastapi_error_logs()
            print("\n✅ All checks completed!")
            
        elif choice == '7':
            print("\n👋 Good luck fixing your API!")
            break
            
        else:
            print("Invalid option")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()