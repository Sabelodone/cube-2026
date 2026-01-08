"""
Database configuration with PostgreSQL and connection pooling.
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Get database URL from environment (REQUIRED - no SQLite fallback)
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable must be set")

# PostgreSQL connection with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=int(os.getenv("CONNECTION_POOL_SIZE", 20)),
    max_overflow=int(os.getenv("MAX_OVERFLOW", 10)),
    pool_timeout=int(os.getenv("POOL_TIMEOUT", 30)),
    pool_pre_ping=True,  # Verify connections before using
    echo=False  # Set to True for SQL debugging
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """
    Dependency to get database session.
    Yields a SQLAlchemy session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
