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
    print("Migrating grade column to string...")
    
    # Check current grade values
    result = db.execute(text("SELECT DISTINCT grade FROM sessions LIMIT 10"))
    grades = [row[0] for row in result]
    print(f"Current grade values: {grades}")
    
    # Update all grade values to string
    db.execute(text("""
        UPDATE sessions 
        SET grade = CASE 
            WHEN typeof(grade) = 'integer' THEN CAST(grade AS TEXT)
            ELSE grade
        END
    """))
    
    db.commit()
    print("✅ Grade column migrated to string successfully!")
    
except Exception as e:
    db.rollback()
    print(f"❌ Error: {e}")
    sys.exit(1)
finally:
    db.close()