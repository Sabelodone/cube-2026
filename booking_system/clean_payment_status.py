# clean_payment_status.py
import sqlite3

conn = sqlite3.connect('tutoring.db')
cursor = conn.cursor()

print("Cleaning payment_status values...")

# Map all values to valid enum values
mappings = {
    'PENDING': 'PENDING',
    'pending': 'PENDING',
    'UNPAID': 'PENDING',  # Map UNPAID to PENDING
    'unpaid': 'PENDING',
    'COMPLETED': 'COMPLETED',
    'completed': 'COMPLETED',
    'FAILED': 'FAILED',
    'failed': 'FAILED',
    'REFUNDED': 'REFUNDED',
    'refunded': 'REFUNDED',
    None: 'PENDING'  # Handle NULL values
}

for old, new in mappings.items():
    if old is None:
        cursor.execute("UPDATE bookings SET payment_status = ? WHERE payment_status IS NULL", (new,))
    else:
        cursor.execute("UPDATE bookings SET payment_status = ? WHERE payment_status = ?", (new, old))
    
    if cursor.rowcount > 0:
        print(f"  Updated {cursor.rowcount} from '{old}' to '{new}'")

conn.commit()

# Verify
cursor.execute("SELECT DISTINCT payment_status FROM bookings ORDER BY payment_status")
final = [row[0] for row in cursor.fetchall()]
print(f"\n✅ Final payment_status values: {final}")

conn.close()