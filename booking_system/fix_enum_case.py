# fix_enum_case.py
import sqlite3

conn = sqlite3.connect('tutoring.db')
cursor = conn.cursor()

print("Fixing enum case issues...")

# Fix booking_status values
status_fixes = {
    'confirmed': 'CONFIRMED',
    'pending': 'PENDING',
    'paid': 'PAID',
    'cancelled': 'CANCELLED',
    'failed': 'FAILED'
}

for old, new in status_fixes.items():
    cursor.execute("""
        UPDATE bookings 
        SET booking_status = ? 
        WHERE booking_status = ?
    """, (new, old))
    updated = cursor.rowcount
    if updated > 0:
        print(f"  Updated {updated} bookings from '{old}' to '{new}'")

# Fix payment_status values
payment_fixes = {
    'pending': 'PENDING',
    'completed': 'COMPLETED',
    'failed': 'FAILED',
    'refunded': 'REFUNDED'
}

for old, new in payment_fixes.items():
    cursor.execute("""
        UPDATE bookings 
        SET payment_status = ? 
        WHERE payment_status = ?
    """, (new, old))
    updated = cursor.rowcount
    if updated > 0:
        print(f"  Updated {updated} bookings payment_status from '{old}' to '{new}'")

conn.commit()

# Verify
print("\n✅ Verification:")
cursor.execute("SELECT DISTINCT booking_status FROM bookings")
statuses = [row[0] for row in cursor.fetchall()]
print(f"  Current booking_status values: {statuses}")

cursor.execute("SELECT DISTINCT payment_status FROM bookings")
statuses = [row[0] for row in cursor.fetchall()]
print(f"  Current payment_status values: {statuses}")

conn.close()