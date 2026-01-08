import sqlite3

def check_table_structure():
    """Check the actual structure of your tables"""
    conn = sqlite3.connect('tutoring.db')
    cursor = conn.cursor()
    
    print("🔍 Checking Database Schema")
    print("="*60)
    
    # Check sessions table
    print("\n📋 SESSIONS table structure:")
    cursor.execute("PRAGMA table_info(sessions)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]}) {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")
    
    # Check bookings table
    print("\n📋 BOOKINGS table structure:")
    cursor.execute("PRAGMA table_info(bookings)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]}) {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")
    
    # Show existing data counts
    print("\n📊 Existing Data Counts:")
    cursor.execute("SELECT COUNT(*) FROM sessions")
    session_count = cursor.fetchone()[0]
    print(f"  Sessions: {session_count}")
    
    cursor.execute("SELECT COUNT(*) FROM bookings")
    booking_count = cursor.fetchone()[0]
    print(f"  Bookings: {booking_count}")
    
    # Show sample data if exists
    if session_count > 0:
        print("\n📅 Sample Sessions:")
        cursor.execute("SELECT id, subject, tutor_name, start_time FROM sessions LIMIT 3")
        for row in cursor.fetchall():
            print(f"  ID: {row[0]}, {row[1]} with {row[2]} at {row[3][:16]}")
    
    conn.close()

if __name__ == "__main__":
    check_table_structure()