# migrate_payment_status_final.py
from app.db.session import SessionLocal, engine
import sqlalchemy as sa

def migrate_direct_sql_safe():
    """Update using direct SQL to avoid enum validation issues"""
    db = SessionLocal()
    
    try:
        print("=== DIRECT SQL MIGRATION ===")
        
        # First, check what we have WITHOUT using ORM models
        print("\n1. Checking current data (raw SQL)...")
        
        # Check payment_status values
        with engine.connect() as conn:
            result = conn.execute(sa.text("""
                SELECT payment_status, COUNT(*) as count 
                FROM bookings 
                GROUP BY payment_status 
                ORDER BY count DESC
            """))
            print("\nCurrent payment_status values:")
            for row in result:
                print(f"  '{row[0]}': {row[1]} records")
        
        # Check booking_status values
        with engine.connect() as conn:
            result = conn.execute(sa.text("""
                SELECT booking_status, COUNT(*) as count 
                FROM bookings 
                GROUP BY booking_status 
                ORDER BY count DESC
            """))
            print("\nCurrent booking_status values:")
            for row in result:
                print(f"  '{row[0]}': {row[1]} records")
        
        # Now update using direct SQL
        print("\n2. Updating data...")
        
        updates = [
            # payment_status updates
            ("UPDATE bookings SET payment_status = 'COMPLETE' WHERE payment_status = 'completed'", "completed → COMPLETE"),
            ("UPDATE bookings SET payment_status = 'COMPLETE' WHERE payment_status = 'COMPLETED'", "COMPLETED → COMPLETE"),
            ("UPDATE bookings SET payment_status = 'COMPLETE' WHERE payment_status = 'complete'", "complete → COMPLETE"),
            ("UPDATE bookings SET payment_status = 'PENDING' WHERE payment_status = 'pending'", "pending → PENDING"),
            ("UPDATE bookings SET payment_status = 'FAILED' WHERE payment_status = 'failed'", "failed → FAILED"),
            
            # booking_status updates  
            ("UPDATE bookings SET booking_status = 'PAID' WHERE booking_status = 'paid'", "paid → PAID"),
            ("UPDATE bookings SET booking_status = 'PENDING' WHERE booking_status = 'pending'", "pending → PENDING"),
            ("UPDATE bookings SET booking_status = 'CONFIRMED' WHERE booking_status = 'confirmed'", "confirmed → CONFIRMED"),
            ("UPDATE bookings SET booking_status = 'CANCELLED' WHERE booking_status = 'cancelled'", "cancelled → CANCELLED"),
            ("UPDATE bookings SET booking_status = 'FAILED' WHERE booking_status = 'failed'", "failed → FAILED"),
        ]
        
        total_updated = 0
        for sql, description in updates:
            result = db.execute(sa.text(sql))
            updated = result.rowcount
            if updated > 0:
                total_updated += updated
                print(f"  {description}: {updated} rows")
        
        db.commit()
        print(f"\n✅ Total updated: {total_updated} rows")
        
        # Verify the updates
        print("\n3. Verifying updates...")
        
        with engine.connect() as conn:
            result = conn.execute(sa.text("""
                SELECT payment_status, COUNT(*) as count 
                FROM bookings 
                GROUP BY payment_status 
                ORDER BY count DESC
            """))
            print("\nFinal payment_status values:")
            for row in result:
                print(f"  '{row[0]}': {row[1]} records")
            
            # Check if any non-standard values remain
            result = conn.execute(sa.text("""
                SELECT COUNT(*) as problematic 
                FROM bookings 
                WHERE payment_status NOT IN ('PENDING', 'COMPLETE', 'FAILED', 'REFUNDED')
            """))
            problematic = result.fetchone()[0]
            if problematic == 0:
                print("  ✅ All payment_status values are valid!")
            else:
                print(f"  ⚠️  {problematic} rows with non-standard payment_status")
                
        with engine.connect() as conn:
            result = conn.execute(sa.text("""
                SELECT booking_status, COUNT(*) as count 
                FROM bookings 
                GROUP BY booking_status 
                ORDER BY count DESC
            """))
            print("\nFinal booking_status values:")
            for row in result:
                print(f"  '{row[0]}': {row[1]} records")
                
            # Check if any non-standard values remain
            result = conn.execute(sa.text("""
                SELECT COUNT(*) as problematic 
                FROM bookings 
                WHERE booking_status NOT IN ('PENDING', 'PAID', 'CONFIRMED', 'CANCELLED', 'FAILED')
            """))
            problematic = result.fetchone()[0]
            if problematic == 0:
                print("  ✅ All booking_status values are valid!")
            else:
                print(f"  ⚠️  {problematic} rows with non-standard booking_status")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    migrate_direct_sql_safe()