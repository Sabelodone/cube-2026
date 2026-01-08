# fix_payment_status.py
import sqlite3

conn = sqlite3.connect('tutoring.db')
cursor = conn.cursor()

print("Fixing payment_status values...")

# Map 'paid' to 'COMPLETED' since that's what your enum expects
cursor.execute("""
    UPDATE bookings 
    SET payment_status = 'COMPLETED' 
    WHERE payment_status = 'paid' OR payment_status = 'PAID'
""")
updated = cursor.rowcount
print(f"  Updated {updated} bookings from 'paid' to 'COMPLETED'")

# Also check for any other mismatches
cursor.execute("SELECT DISTINCT payment_status FROM bookings")
statuses = [row[0] for row in cursor.fetchall()]
print(f"\nCurrent payment_status values: {statuses}")

# Fix case issues for other values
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
    updated = cursor.rowcount
    if updated > 0:
        print(f"  Updated {updated} from '{old}' to '{new}'")

conn.commit()

# Verify
print("\n✅ Verification:")
cursor.execute("SELECT DISTINCT payment_status FROM bookings")
statuses = [row[0] for row in cursor.fetchall()]
print(f"  Final payment_status values: {statuses}")

conn.close()