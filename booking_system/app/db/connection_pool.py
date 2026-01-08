# app/db/connection_pool.py
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

class DatabasePool:
    _instance = None
    _engine = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_engine()
        return cls._instance
    
    def _init_engine(self):
        """Initialize connection pool with PostgreSQL"""
        DATABASE_URL = os.getenv("DATABASE_URL")
        
        # Configure connection pool
        self._engine = create_engine(
            DATABASE_URL,
            poolclass=QueuePool,
            pool_size=20,  # Maximum connections in pool
            max_overflow=10,  # Additional connections when pool is full
            pool_timeout=30,  # Seconds to wait for connection
            pool_recycle=3600,  # Recycle connections after 1 hour
            pool_pre_ping=True,  # Verify connection before using
            echo=False  # Set to True for debugging SQL
        )
        
        # Create session factory with proper settings
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self._engine,
            expire_on_commit=False  # Important for performance
        )
    
    def get_session(self):
        """Get a database session from the pool"""
        return self.SessionLocal()
    
    def get_engine(self):
        """Get the engine for raw SQL operations"""
        return self._engine

# Singleton instance
db_pool = DatabasePool()

# Update your existing database.py
def get_db():
    """
    FastAPI dependency for database sessions.
    Uses connection pooling.
    """
    db = db_pool.get_session()
    try:
        yield db
    finally:
        db.close()