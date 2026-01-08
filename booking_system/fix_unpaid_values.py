# fix_unpaid_values.py
import sqlite3

conn = sqlite3.connect('tutoring.db')
cursor = conn.cursor()

print("Fixing 'unpaid' values in database...")

# Check what values exist
cursor.execute("SELECT DISTINCT payment_status FROM bookings")
current_values = [row[0] for row in cursor.fetchall()]
print(f"Current payment_status values: {current_values}")

# Fix 'unpaid' to 'PENDING'
cursor.execute("""
    UPDATE bookings 
    SET payment_status = 'PENDING' 
    WHERE payment_status = 'unpaid' OR payment_status = 'UNPAID'
""")
updated = cursor.rowcount
print(f"Updated {updated} bookings from 'unpaid' to 'PENDING'")

# Also fix case issues
fixes = [
    ('PENDING', 'PENDING'),
    ('pending', 'PENDING'),
    ('COMPLETED', 'COMPLETED'),
    ('completed', 'COMPLETED'),
    ('FAILED', 'FAILED'),
    ('failed', 'FAILED'),
    ('REFUNDED', 'REFUNDED'),
    ('refunded', 'REFUNDED')
]

for old, new in fixes:
    cursor.execute("""
        UPDATE bookings 
        SET payment_status = ? 
        WHERE payment_status = ?
    """, (new, old))
    if cursor.rowcount > 0:
        print(f"  Updated {cursor.rowcount} from '{old}' to '{new}'")

conn.commit()

# Verify
cursor.execute("SELECT DISTINCT payment_status FROM bookings ORDER BY payment_status")
final_values = [row[0] for row in cursor.fetchall()]
print(f"\nFinal payment_status values: {final_values}")

conn.close()