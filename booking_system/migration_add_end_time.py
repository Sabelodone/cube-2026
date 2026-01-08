import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create engine
engine = create_engine(settings.DATABASE_URL)

# Create a session
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    # Check if end_time column exists
    result = db.execute(text("PRAGMA table_info(sessions)"))
    columns = [row[1] for row in result]
    
    if 'end_time' not in columns:
        print("Adding end_time column to sessions table...")
        # Add the column
        db.execute(text("ALTER TABLE sessions ADD COLUMN end_time DATETIME"))
        
        # Set default end_time (1 hour after start_time for now)
        db.execute(text("""
            UPDATE sessions 
            SET end_time = datetime(start_time, '+1 hour')
            WHERE end_time IS NULL
        """))
        
        db.commit()
        print("✅ Migration completed successfully!")
    else:
        print("✅ end_time column already exists")
        
except Exception as e:
    db.rollback()
    print(f"❌ Migration failed: {e}")
    sys.exit(1)
finally:
    db.close()