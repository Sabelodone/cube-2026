# test_migration.py
import sqlite3

def test_migration():
    conn = sqlite3.connect('tutoring.db')
    cursor = conn.cursor()
    
    # Check the structure
    cursor.execute("PRAGMA table_info(bookings)")
    columns = cursor.fetchall()
    
    print("Current bookings table structure:")
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    # Try to insert a test booking
    try:
        cursor.execute("""
            INSERT INTO bookings 
            (session_id, student_name, student_email, student_phone, 
             student_grade, student_subject, amount, booking_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            1,  # session_id
            "Test Student",
            "test@example.com",
            "+27112223333",
            12,  # student_grade
            "Mathematics",  # student_subject
            200.00,
            "pending"
        ))
        
        conn.commit()
        print("\n✅ Test booking inserted successfully!")
        
        # Get the last inserted booking
        cursor.execute("SELECT * FROM bookings ORDER BY id DESC LIMIT 1")
        booking = cursor.fetchone()
        
        print("\n📋 Test booking details:")
        if booking:
            # Get column names
            cursor.execute("PRAGMA table_info(bookings)")
            col_names = [col[1] for col in cursor.fetchall()]
            
            for name, value in zip(col_names, booking):
                print(f"  {name}: {value}")
    
    except Exception as e:
        print(f"\n❌ Error inserting test booking: {e}")
    
    finally:
        conn.close()

if __name__ == "__main__":
    test_migration()