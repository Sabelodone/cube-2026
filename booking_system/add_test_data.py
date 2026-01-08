import sqlite3
from datetime import datetime, timedelta

def add_test_data():
    conn = sqlite3.connect('tutoring.db')
    cursor = conn.cursor()
    
    print("Adding test data to database...")
    
    # Clear existing data first
    cursor.execute("DELETE FROM bookings")
    cursor.execute("DELETE FROM sessions")
    
    # Add sample sessions
    sessions_data = [
        ('Mathematics', 'Grade 10', '2024-01-15 14:00:00', 'Dr. Smith', 50.00, 'group', 10, 0, 1),
        ('Physics', 'Grade 11', '2024-01-16 15:00:00', 'Prof. Johnson', 60.00, 'private', 1, 0, 1),
        ('Chemistry', 'Grade 12', '2024-01-17 16:00:00', 'Dr. Williams', 55.00, 'group', 8, 0, 1),
        ('Biology', 'Grade 10', '2024-01-18 14:30:00', 'Ms. Davis', 45.00, 'group', 12, 0, 1),
        ('English', 'Grade 11', '2024-01-19 13:00:00', 'Mr. Brown', 40.00, 'private', 1, 0, 1)
    ]
    
    cursor.executemany("""
        INSERT INTO sessions (subject, grade, start_time, tutor_name, price, 
                             session_type, max_students, current_students, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sessions_data)
    
    # Get the session IDs we just inserted
    cursor.execute("SELECT id FROM sessions")
    session_ids = [row[0] for row in cursor.fetchall()]
    
    # Add sample bookings
    bookings_data = [
        (session_ids[0], 'John Doe', 'john@email.com', '123-456-7890', 50.00, 'USD', 
         'confirmed', 'paid', 'stripe', 'pay_ref_001', 'order_001', 
         datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 
         datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
         datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        
        (session_ids[1], 'Jane Smith', 'jane@email.com', '098-765-4321', 60.00, 'USD',
         'confirmed', 'paid', 'paypal', 'pay_ref_002', 'order_002',
         (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
         datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
         (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')),
        
        (session_ids[2], 'Bob Wilson', 'bob@email.com', '555-123-4567', 55.00, 'USD',
         'pending', 'unpaid', None, None, None,
         datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
         datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
         None)
    ]
    
    cursor.executemany("""
        INSERT INTO bookings (session_id, student_name, student_email, student_phone, 
                             amount, currency, booking_status, payment_status, 
                             payment_gateway, payment_reference, merchant_order_id,
                             created_at, updated_at, paid_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, bookings_data)
    
    conn.commit()
    
    # Verify data was added
    cursor.execute("SELECT COUNT(*) FROM sessions")
    sessions_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM bookings")
    bookings_count = cursor.fetchone()[0]
    
    print(f"\n✅ Added {sessions_count} sessions and {bookings_count} bookings")
    
    # Show the data
    print("\n=== Sessions ===")
    cursor.execute("SELECT id, subject, tutor_name, start_time FROM sessions")
    for row in cursor.fetchall():
        print(f"ID: {row[0]}, Subject: {row[1]}, Tutor: {row[2]}, Time: {row[3]}")
    
    print("\n=== Bookings ===")
    cursor.execute("SELECT id, session_id, student_name, booking_status, payment_status FROM bookings")
    for row in cursor.fetchall():
        print(f"ID: {row[0]}, Session: {row[1]}, Student: {row[2]}, Status: {row[3]}, Payment: {row[4]}")
    
    conn.close()

if __name__ == "__main__":
    add_test_data()