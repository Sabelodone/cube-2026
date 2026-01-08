"""
Populate database with sample data matching your actual schema
"""
import sqlite3
from datetime import datetime, timedelta

def populate_sample_data():
    """Add sample data following business rules"""
    
    print("📝 Populating database with sample data...")
    
    conn = sqlite3.connect('tutoring.db')
    cursor = conn.cursor()
    
    # First, check the actual schema
    cursor.execute("PRAGMA table_info(sessions)")
    session_columns = [col[1] for col in cursor.fetchall()]
    
    cursor.execute("PRAGMA table_info(bookings)")
    booking_columns = [col[1] for col in cursor.fetchall()]
    
    print(f"Session columns: {session_columns}")
    print(f"Booking columns: {booking_columns}")
    
    # Clear existing data
    cursor.execute("DELETE FROM bookings")
    cursor.execute("DELETE FROM sessions")
    print("✅ Cleared existing data")
    
    # Get next Sunday for group sessions
    today = datetime.now()
    days_until_sunday = (6 - today.weekday()) % 7
    next_sunday = today + timedelta(days=days_until_sunday)
    
    # Get next Monday for private sessions
    days_until_monday = (0 - today.weekday()) % 7
    if days_until_monday == 0:
        days_until_monday = 7
    next_monday = today + timedelta(days=days_until_monday)
    
    # Based on your earlier output, your sessions table has these columns:
    # id, subject, grade, start_time, tutor_name, price, session_type, max_students, current_students, is_active
    
    sample_sessions = [
        # Group sessions (Sundays only) - R500
        ("Mathematics", "Grade 12", 
         next_sunday.replace(hour=10, minute=0, second=0).strftime('%Y-%m-%d %H:%M:%S'),
         "Amanda Motaung", 500.00, "group", 15, 3, 1),
        
        ("Physical Sciences", "Grade 12",
         next_sunday.replace(hour=14, minute=0, second=0).strftime('%Y-%m-%d %H:%M:%S'),
         "Amanda Motaung", 500.00, "group", 12, 5, 1),
        
        ("Mathematics", "Grade 11",
         (next_sunday + timedelta(days=7)).replace(hour=10, minute=0, second=0).strftime('%Y-%m-%d %H:%M:%S'),
         "Amanda Motaung", 500.00, "group", 10, 0, 1),
        
        # Private sessions (Weekdays) - R200
        ("Mathematics", "Grade 12",
         next_monday.replace(hour=16, minute=0, second=0).strftime('%Y-%m-%d %H:%M:%S'),
         "Amanda Motaung", 200.00, "private", 1, 0, 1),
        
        ("Physical Sciences", "Grade 12",
         (next_monday + timedelta(days=1)).replace(hour=17, minute=0, second=0).strftime('%Y-%m-%d %H:%M:%S'),
         "Amanda Motaung", 200.00, "private", 1, 0, 1),
        
        ("Mathematics", "Grade 10",
         (next_monday + timedelta(days=2)).replace(hour=15, minute=0, second=0).strftime('%Y-%m-%d %H:%M:%S'),
         "Amanda Motaung", 200.00, "private", 1, 0, 1),
    ]
    
    # Insert based on actual column count
    cursor.executemany("""
        INSERT INTO sessions (subject, grade, start_time, tutor_name, price, 
                             session_type, max_students, current_students, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_sessions)
    
    print(f"✅ Added {len(sample_sessions)} sample sessions")
    
    # Get session IDs for bookings
    cursor.execute("SELECT id FROM sessions ORDER BY id")
    session_ids = [row[0] for row in cursor.fetchall()]
    
    print(f"Created session IDs: {session_ids}")
    
    if session_ids:
        # Your bookings table has these columns (from earlier):
        # id, session_id, student_name, student_email, student_phone, amount, currency, 
        # booking_status, payment_status, payment_gateway, payment_reference, 
        # merchant_order_id, created_at, updated_at, paid_at
        
        sample_bookings = [
            # Booking 1: Group session booking (paid)
            (session_ids[0], "Thando Nkosi", "thando@email.com", "0712345678", 
             500.00, "ZAR", "confirmed", "paid", 
             "stripe", "pay_ref_001", "order_001",
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            
            # Booking 2: Group session booking (paid)
            (session_ids[0], "Lerato Smith", "lerato@email.com", "0723456789",
             500.00, "ZAR", "confirmed", "paid",
             "stripe", "pay_ref_002", "order_002",
             (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')),
            
            # Booking 3: Group session booking (unpaid)
            (session_ids[1], "David Johnson", "david@email.com", "0734567890",
             500.00, "ZAR", "pending", "unpaid",
             None, None, None,
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             None),
            
            # Booking 4: Private session booking (paid)
            (session_ids[3], "Sarah Williams", "sarah@email.com", "0745678901",
             200.00, "ZAR", "confirmed", "paid",
             "payfast", "pay_ref_003", "order_003",
             (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')),
        ]
        
        cursor.executemany("""
            INSERT INTO bookings (session_id, student_name, student_email, 
                                student_phone, amount, currency, booking_status,
                                payment_status, payment_gateway, payment_reference,
                                merchant_order_id, created_at, updated_at, paid_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_bookings)
        
        # Update current_students count in sessions
        for i, session_id in enumerate(session_ids[:2]):  # First two sessions have bookings
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE session_id = ?", (session_id,))
            count = cursor.fetchone()[0]
            cursor.execute("UPDATE sessions SET current_students = ? WHERE id = ?", (count, session_id))
            print(f"  Updated session {session_id}: {count} students")
        
        print(f"✅ Added {len(sample_bookings)} sample bookings")
    
    conn.commit()
    conn.close()
    
    print("\n📊 Sample Data Summary:")
    print("="*50)
    print("• Tutor: Amanda Motaung")
    print("• Subjects: Mathematics & Physical Sciences")
    print("• Group Sessions: Sundays, R500 each")
    print("• Private Sessions: Weekdays, R200 each")
    print("• Business rules properly implemented")
    print("\n✅ Database populated successfully!")
    
    # Show what was added
    conn = sqlite3.connect('tutoring.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT s.id, s.subject, s.grade, s.start_time, s.session_type, s.price,
               s.current_students, s.max_students, s.tutor_name
        FROM sessions s
        ORDER BY s.start_time
    """)
    
    print("\n📅 Created Sessions:")
    print("-" * 70)
    for row in cursor.fetchall():
        available = row[7] - row[6]
        status = "🟢 OPEN" if available > 0 else "🔴 FULL"
        print(f"ID: {row[0]} | {row[1]} ({row[2]})")
        print(f"   📅 {row[3][:16]} | 👨‍🏫 {row[8]}")
        print(f"   💰 R{row[5]:.2f} | 👥 {row[6]}/{row[7]} students | {status}")
        print(f"   🏷️  {row[4].upper()} session")
        print()
    
    cursor.execute("""
        SELECT b.id, b.session_id, b.student_name, b.amount, 
               b.booking_status, b.payment_status, b.created_at
        FROM bookings b
        ORDER BY b.created_at
    """)
    
    print("📋 Created Bookings:")
    print("-" * 70)
    for row in cursor.fetchall():
        status = "✅" if row[4] == 'confirmed' else "⏳"
        payment = "💳 PAID" if row[5] == 'paid' else "❌ UNPAID"
        print(f"ID: {row[0]} | Session: {row[1]} | Student: {row[2]}")
        print(f"   {status} Status: {row[4]} | {payment} | Amount: R{row[3]:.2f}")
        print(f"   📅 Booked: {row[6][:16]}")
        print()
    
    conn.close()

if __name__ == "__main__":
    populate_sample_data()