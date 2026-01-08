# add_sessions.py - FOR SQLITE DATABASE
import sqlite3
from datetime import datetime, timedelta
import os

print("=" * 60)
print("ADDING SESSIONS TO SQLITE DATABASE (tutoring.db)")
print("=" * 60)

# Check if we're in the right directory
print(f"\n📁 Current directory: {os.getcwd()}")
print("📋 Files in directory:")
for file in os.listdir('.'):
    if file.endswith('.db') or file.endswith('.py'):
        print(f"   - {file}")

# Check if database exists
db_file = "tutoring.db"
if not os.path.exists(db_file):
    print(f"\n❌ ERROR: {db_file} not found!")
    print("💡 Please make sure:")
    print("   1. You're in the booking_system folder")
    print("   2. Your FastAPI has created the database")
    print("\n✅ Run this command first:")
    print("   uvicorn app.main:app --reload")
    print("   (Let it start, then stop it with CTRL+C)")
    exit(1)

print(f"\n✅ Found database: {db_file}")

# Connect to SQLite
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Check if sessions table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
if not cursor.fetchone():
    print("\n❌ ERROR: 'sessions' table doesn't exist!")
    print("💡 Your database is empty. First run your FastAPI to create tables:")
    print("\n   cd C:\\Users\\HP\\OneDrive\\Documents\\cube-2026\\booking_system")
    print("   uvicorn app.main:app --reload")
    print("\n   Wait for it to start, then stop it with CTRL+C")
    print("   Then run this script again")
    conn.close()
    exit(1)

# Count current sessions
cursor.execute("SELECT COUNT(*) FROM sessions")
count = cursor.fetchone()[0]
print(f"\n📊 Current sessions in database: {count}")

if count > 0:
    print("\n⚠️  Sessions already exist in database")
    print("   You can still add more or refresh your browser to see them")
    print("   Go to: http://localhost:3000/booking")
    response = input("\nAdd more sessions anyway? (y/n): ")
    if response.lower() != 'y':
        print("\n✅ Exiting. Refresh your browser to see existing sessions.")
        conn.close()
        exit(0)

# Create sample sessions
print("\n➕ Creating sample sessions...")
now = datetime.now()

sessions = [
    # (subject, grade, session_type, start_time, tutor_name, price, max_students, current_students, is_active)
    ('Mathematics', '10', 'group', (now + timedelta(days=1, hours=10)).isoformat(), 'Dr. James Wilson', 500.00, 15, 8, 1),
    ('Mathematics', '11', 'private', (now + timedelta(days=2, hours=14)).isoformat(), 'Prof. Sarah Chen', 200.00, 1, 0, 1),
    ('Mathematics', '12', 'group', (now + timedelta(days=3, hours=16)).isoformat(), 'Mr. David Johnson', 550.00, 12, 5, 1),
    ('Physical Sciences', '10', 'group', (now + timedelta(days=1, hours=13)).isoformat(), 'Dr. Michael Brown', 500.00, 15, 6, 1),
    ('Physical Sciences', '11', 'private', (now + timedelta(days=2, hours=11)).isoformat(), 'Ms. Emily Davis', 200.00, 1, 0, 1),
    ('Physical Sciences', '12', 'group', (now + timedelta(days=3, hours=9)).isoformat(), 'Prof. Robert Taylor', 550.00, 12, 9, 1),
]

try:
    # Insert sessions
    cursor.executemany('''
        INSERT INTO sessions 
        (subject, grade, session_type, start_time, tutor_name, price, max_students, current_students, is_active) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sessions)
    
    conn.commit()
    print(f"✅ SUCCESS: Added {len(sessions)} sessions to database!")
    
    # Show summary
    cursor.execute("SELECT COUNT(*) FROM sessions")
    total = cursor.fetchone()[0]
    print(f"📊 Total sessions now: {total}")
    
    # Show all sessions
    print("\n" + "=" * 60)
    print("ALL SESSIONS IN DATABASE:")
    print("=" * 60)
    
    cursor.execute('''
        SELECT id, subject, grade, session_type, start_time, tutor_name, price, 
               max_students, current_students
        FROM sessions 
        ORDER BY start_time
    ''')
    
    all_sessions = cursor.fetchall()
    for row in all_sessions:
        session_id, subject, grade, session_type, start_time, tutor_name, price, max_students, current_students = row
        spots_left = max_students - current_students
        
        # Format date
        try:
            dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            date_str = dt.strftime("%a, %b %d at %I:%M %p")
        except:
            date_str = start_time[:16]
        
        print(f"\n   🆔 ID: {session_id}")
        print(f"   📚 {subject} - Grade {grade}")
        print(f"   👥 Type: {session_type.upper()} ({'Group' if session_type == 'group' else '1-on-1 Private'})")
        print(f"   ⏰ When: {date_str}")
        print(f"   👨‍🏫 Tutor: {tutor_name}")
        print(f"   💰 Price: R{price:.2f}")
        print(f"   🎟️  Spots: {current_students}/{max_students} ({spots_left} left)")
        print(f"   {'✅ AVAILABLE' if spots_left > 0 else '❌ FULL'}")
    
except sqlite3.Error as e:
    print(f"\n❌ ERROR: {e}")
    
    # Debug: Show table structure
    print("\n🔧 Debugging - Table structure:")
    cursor.execute("PRAGMA table_info(sessions)")
    columns = cursor.fetchall()
    print("   Columns in 'sessions' table:")
    for col in columns:
        print(f"   - {col[1]} ({col[2]})")

finally:
    conn.close()

print("\n" + "=" * 60)
print("NEXT STEPS:")
print("=" * 60)
print("1. ✅ Sessions are now in your database")
print("2. 🌐 Start your FastAPI backend:")
print("      uvicorn app.main:app --reload")
print("3. 📱 Open your browser and go to:")
print("      http://localhost:3000/booking")
print("4. 🔄 Refresh the page to see sessions")
print("5. 🎯 Click 'Book Now' to test the modal")
print("=" * 60)

# Quick test - check if API is running
print("\n🔍 Quick API test (optional):")
print("   After starting FastAPI, visit in browser:")
print("   http://localhost:8000/api/v1/sessions/available")
print("   You should see JSON data with the sessions")