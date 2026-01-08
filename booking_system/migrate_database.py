# migrate_database.py
import sys
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def get_database_url():
    """Get database URL from settings or use default"""
    try:
        # Try to import from your config
        from app.core.config import settings
        return settings.DATABASE_URL
    except ImportError:
        # Fallback to default SQLite
        return "sqlite:///./tutoring.db"

def check_table_exists(db, table_name):
    """Check if a table exists in the database"""
    try:
        if 'sqlite' in get_database_url():
            result = db.execute(text(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'"))
            return result.fetchone() is not None
        else:
            # For other databases
            result = db.execute(text(f"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '{table_name}')"))
            return result.scalar()
    except:
        return False

def run_migration():
    print("=" * 60)
    print("DATABASE MIGRATION SCRIPT")
    print("=" * 60)
    
    # Get database URL
    db_url = get_database_url()
    print(f"\n📦 Database: {db_url}")
    
    # Create engine
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # 1. Check if bookings table exists
        print(f"\n[1/4] Checking if 'bookings' table exists...")
        if not check_table_exists(db, 'bookings'):
            print("   ❌ 'bookings' table not found!")
            print("   ℹ️  Please run your database initialization first")
            return False
        print("   ✅ 'bookings' table exists")
        
        # 2. Check current columns
        print(f"\n[2/4] Checking current columns...")
        
        if 'sqlite' in db_url:
            # SQLite
            result = db.execute(text("PRAGMA table_info(bookings)"))
            columns = []
            column_details = []
            for row in result:
                columns.append(row[1])  # column name
                column_details.append({
                    'name': row[1],
                    'type': row[2],
                    'nullable': not row[3]  # 0 means NOT NULL
                })
            
            print(f"   Found {len(columns)} columns:")
            for col in column_details:
                nullable = "NULL" if col['nullable'] else "NOT NULL"
                print(f"     - {col['name']} ({col['type']}) {nullable}")
        
        # 3. Add missing columns
        print(f"\n[3/4] Adding missing columns...")
        
        columns_to_add = [
            ('student_grade', 'INTEGER'),
            ('student_subject', 'VARCHAR(100)')
        ]
        
        added_count = 0
        for col_name, col_type in columns_to_add:
            if col_name not in columns:
                print(f"   ➕ Adding '{col_name}' ({col_type})...")
                try:
                    db.execute(text(f"ALTER TABLE bookings ADD COLUMN {col_name} {col_type}"))
                    added_count += 1
                    print(f"     ✅ Added successfully")
                except Exception as e:
                    print(f"     ⚠️  Could not add {col_name}: {e}")
            else:
                print(f"   ✓ '{col_name}' already exists")
        
        # 4. Also update sessions table if needed
        print(f"\n[4/4] Checking sessions table...")
        if check_table_exists(db, 'sessions'):
            # Check grade column type
            if 'sqlite' in db_url:
                result = db.execute(text("PRAGMA table_info(sessions)"))
                session_columns = [row[1] for row in result]
                
                if 'grade' in session_columns:
                    # Check a sample of grade values
                    result = db.execute(text("SELECT grade FROM sessions LIMIT 3"))
                    samples = [row[0] for row in result]
                    print(f"   Sample grade values: {samples}")
                    
                    # Ensure grade is string
                    print(f"   Ensuring grade values are stored as text...")
                    db.execute(text("""
                        UPDATE sessions 
                        SET grade = CAST(grade AS TEXT) 
                        WHERE typeof(grade) = 'integer'
                    """))
                    updated = db.execute(text("SELECT changes()")).scalar()
                    if updated > 0:
                        print(f"     ✅ Converted {updated} grade values to text")
        
        # Commit all changes
        db.commit()
        
        print(f"\n" + "=" * 40)
        print(f"✅ MIGRATION COMPLETED")
        print(f"   Added {added_count} new columns")
        print(f"=" * 40)
        
        return True
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()
        print(f"\n🔒 Database connection closed")

def verify_migration():
    """Verify the migration was successful"""
    print(f"\n" + "=" * 40)
    print(f"🔍 VERIFICATION")
    print(f"=" * 40)
    
    db_url = get_database_url()
    engine = create_engine(db_url)
    
    with engine.connect() as conn:
        if 'sqlite' in db_url:
            result = conn.execute(text("PRAGMA table_info(bookings)"))
            columns = []
            for row in result:
                columns.append({
                    'name': row[1],
                    'type': row[2]
                })
            
            print(f"\nFinal 'bookings' table structure:")
            for col in columns:
                print(f"  - {col['name']} ({col['type']})")
            
            # Check if our columns are there
            required_columns = ['student_grade', 'student_subject']
            for req in required_columns:
                if any(col['name'] == req for col in columns):
                    print(f"  ✅ {req}: PRESENT")
                else:
                    print(f"  ❌ {req}: MISSING")
    
    print(f"\n✅ Verification complete")

if __name__ == "__main__":
    print("Starting database migration...\n")
    
    # Run migration
    if run_migration():
        # Verify
        verify_migration()
        
        print(f"\n🎉 All done! Your database is ready for the new booking system.")
        print(f"   The new columns 'student_grade' and 'student_subject' have been added.")
    else:
        print(f"\n❌ Migration failed. Please check the error messages above.")
        sys.exit(1)