# create_postgres_test_data.py - Create test data for PostgreSQL
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
# from app.db.d  # Removed unresolved/incomplete import