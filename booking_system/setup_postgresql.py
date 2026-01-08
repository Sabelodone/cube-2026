# setup_postgresql.py - Setup PostgreSQL database
import os
import sys
import subprocess
from pathlib import Path
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import time

def check_postgresql_installed():
    """Check if PostgreSQL is installed."""
    print("Checking PostgreSQL installation...")
    
    try:
        # Try to connect to default PostgreSQL
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="password"
        )
        conn.close()
        print("✅ PostgreSQL is running and accessible")
        return True
    except psycopg2.OperationalError as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        print("\nYou need to install and run PostgreSQL.")
        return False

def install_postgresql_windows():
    """Guide for installing PostgreSQL on Windows."""
    print("\n" + "="*60)
    print("POSTGRESQL INSTALLATION GUIDE FOR WINDOWS")
    print("="*60)
    
    print("\nOption 1: Install PostgreSQL via installer:")
    print("   1. Download from: https://www.postgresql.org/download/windows/")
    print("   2. Run the installer")
    print("   3. Remember the password you set (default is often 'postgres')")
    print("   4. Make sure to install pgAdmin if you want a GUI")
    
    print("\nOption 2: Use Docker (Recommended for development):")
    print("   1. Install Docker Desktop: https://www.docker.com/products/docker-desktop/")
    print("   2. Run: docker run --name tutoring-postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres")
    
    print("\nOption 3: Use cloud PostgreSQL (Free tiers available):")
    print("   - Supabase: https://supabase.com (Free tier)")
    print("   - Neon: https://neon.tech (Free tier)")
    print("   - AWS RDS: Free tier for 12 months")
    
    return False

def create_database():
    """Create the tutoring database."""
    print("\nCreating PostgreSQL database...")
    
    try:
        # Connect to PostgreSQL server
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="password",
            database="postgres"  # Connect to default database
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'tutoring_db'")
        exists = cursor.fetchone()
        
        if not exists:
            # Create database
            cursor.execute("CREATE DATABASE tutoring_db")
            print("✅ Database 'tutoring_db' created successfully")
        else:
            print("✅ Database 'tutoring_db' already exists")
        
        # Close connection
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables():
    """Create tables in the database."""
    print("\nCreating tables...")
    
    try:
        # Import after PostgreSQL is set up
        from app.db.database import engine, Base
        from app.db.models import Session, Booking
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ All tables created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_indexes():
    """Create performance indexes for PostgreSQL."""
    print("\nCreating performance indexes...")
    
    try:
        from app.db.database import engine
        
        # SQL for creating indexes
        indexes_sql = [
            # Index for active future sessions
            """
            CREATE INDEX IF NOT EXISTS idx_sessions_active_future 
            ON sessions (is_active, start_time) 
            WHERE is_active = true AND start_time > NOW();
            """,
            
            # Index for available sessions (common query)
            """
            CREATE INDEX IF NOT EXISTS idx_sessions_available 
            ON sessions (subject, grade, session_type, start_time)
            WHERE is_active = true 
              AND is_bookable = true 
              AND start_time > NOW() 
              AND current_students < max_students;
            """,
            
            # Index for bookings by status
            """
            CREATE INDEX IF NOT EXISTS idx_bookings_status 
            ON bookings (booking_status, payment_status, created_at);
            """,
            
            # Index for sessions by subject and grade
            """
            CREATE INDEX IF NOT EXISTS idx_sessions_subject_grade 
            ON sessions (subject, grade, session_type);
            """,
        ]
        
        with engine.connect() as connection:
            for sql in indexes_sql:
                try:
                    connection.execute(text(sql))
                except Exception as e:
                    print(f"   Note: Could not create index: {e}")
        
        print("✅ Performance indexes created")
        return True
        
    except Exception as e:
        print(f"❌ Error creating indexes: {e}")
        return False

def test_connection():
    """Test the PostgreSQL connection."""
    print("\nTesting PostgreSQL connection...")
    
    try:
        from app.db.database import SessionLocal
        
        db = SessionLocal()
        
        # Simple test query
        result = db.execute(text("SELECT version()"))
        version = result.fetchone()[0]
        
        print(f"✅ Connected to PostgreSQL: {version}")
        
        # Test tables
        result = db.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        tables = [row[0] for row in result]
        print(f"✅ Tables in database: {tables}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def setup_requirements():
    """Install PostgreSQL dependencies."""
    print("\nInstalling PostgreSQL dependencies...")
    
    requirements = [
        "psycopg2-binary",  # PostgreSQL adapter
        "sqlalchemy",       # Already installed, but ensure latest
        "alembic",          # Database migrations
    ]
    
    for package in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"   ✅ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"   ❌ Failed to install {package}")
    
    return True

def create_migration_setup():
    """Create Alembic migration setup."""
    print("\nSetting up database migrations...")
    
    try:
        # Create alembic.ini
        alembic_content = '''[alembic]
script_location = migrations
sqlalchemy.url = %(DATABASE_URL)s

[post_write_hooks]
hooks = black
black.type = console_scripts
black.entrypoint = black
black.options = -l 88

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
'''
        
        # Create migrations directory
        migrations_dir = Path(__file__).parent / "migrations"
        migrations_dir.mkdir(exist_ok=True)
        
        # Create alembic.ini
        alembic_path = Path(__file__).parent / "alembic.ini"
        with open(alembic_path, 'w') as f:
            f.write(alembic_content)
        
        print("✅ Created alembic.ini")
        
        # Initialize Alembic
        env_py_content = '''from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.database import Base
from app.db.models import Session, Booking

# this is the Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set sqlalchemy.url from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/tutoring_db")
config.set_main_option("sqlalchemy.url", DATABASE_URL)

target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
'''
        
        env_path = migrations_dir / "env.py"
        with open(env_path, 'w') as f:
            f.write(env_py_content)
        
        # Create script.py.mako template
        script_mako = '''"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
'''
        
        script_path = migrations_dir / "script.py.mako"
        with open(script_path, 'w') as f:
            f.write(script_mako)
        
        print("✅ Set up Alembic migrations")
        return True
        
    except Exception as e:
        print(f"❌ Error setting up migrations: {e}")
        return False

def main():
    print("="*70)
    print("POSTGRESQL SETUP FOR TUTORING BOOKING SYSTEM")
    print("="*70)
    
    # Check PostgreSQL
    if not check_postgresql_installed():
        install_postgresql_windows()
        print("\nAfter installing PostgreSQL, run this script again.")
        return
    
    # Setup steps
    steps = [
        ("Installing dependencies", setup_requirements),
        ("Creating database", create_database),
        ("Creating tables", create_tables),
        ("Creating performance indexes", create_indexes),
        ("Setting up migrations", create_migration_setup),
        ("Testing connection", test_connection),
    ]
    
    all_success = True
    for step_name, step_func in steps:
        print(f"\n▶ {step_name}...")
        try:
            if step_func():
                print(f"   ✅ {step_name} successful")
            else:
                print(f"   ❌ {step_name} failed")
                all_success = False
        except Exception as e:
            print(f"   ❌ {step_name} error: {e}")
            all_success = False
    
    print("\n" + "="*70)
    
    if all_success:
        print("✅ POSTGRESQL SETUP COMPLETE!")
        print("="*70)
        
        print("\n📋 NEXT STEPS:")
        print("1. Update your .env file with PostgreSQL URL")
        print("2. Create test data: python create_postgres_test_data.py")
        print("3. Start server: python -m uvicorn app.main:app --reload")
        print("4. Test: curl http://localhost:8000/api/v1/sessions/available")
        
        print("\n🔧 For production:")
        print("   - Use environment variables for database credentials")
        print("   - Set up connection pooling in database.py")
        print("   - Consider using pgBouncer for connection pooling")
        print("   - Set up regular backups")
        
    else:
        print("❌ Some setup steps failed")
        print("="*70)
        print("\n💡 Troubleshooting tips:")
        print("   - Make sure PostgreSQL is running")
        print("   - Check if port 5432 is open")
        print("   - Verify username/password in .env")
        print("   - Try: sudo systemctl restart postgresql (Linux/Mac)")
        print("   - Or restart PostgreSQL service (Windows)")

if __name__ == "__main__":
    # Need to add this import after checking
    from sqlalchemy import text
    main()