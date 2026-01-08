import psycopg2
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

print("=" * 70)
print("RAW SQL POSTGRESQL SETUP - CLEAN VERSION")
print("=" * 70)

# Load environment
load_dotenv()
db_url = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:Olweth%403@localhost:5432/tutoring_db"
)

# Parse connection details
parts = db_url.replace("postgresql://", "").split("@")
credentials, host_db = parts[0], parts[1]
username, password = credentials.split(":", 1)
host_port, database = host_db.split("/", 1)

# Decode password
password = password.replace("%40", "@")

print(f"Connecting to: {host_port}/{database}")
print(f"Username: {username}")

try:
    # Connect to PostgreSQL
    conn = psycopg2.connect(
        host=host_port.split(":")[0],
        port=int(host_port.split(":")[1]) if ":" in host_port else 5432,
        user=username,
        password=password,
        database=database
    )
    conn.autocommit = True
    cursor = conn.cursor()

    print("[OK] Connected to PostgreSQL")

    # ------------------------------------------------------------------
    # DROP TABLES
    # ------------------------------------------------------------------
    print("\nDropping existing tables...")
    cursor.execute("DROP TABLE IF EXISTS bookings CASCADE")
    cursor.execute("DROP TABLE IF EXISTS sessions CASCADE")
    print("[OK] Dropped existing tables")

    # ------------------------------------------------------------------
    # CREATE SESSIONS TABLE
    # ------------------------------------------------------------------
    print("\nCreating sessions table...")
    cursor.execute("""
        CREATE TABLE sessions (
            id SERIAL PRIMARY KEY,
            subject VARCHAR NOT NULL,
            grade VARCHAR NOT NULL,
            session_type VARCHAR NOT NULL,
            tutor_name VARCHAR NOT NULL DEFAULT 'Amanda Motaung',
            start_time TIMESTAMP NOT NULL,
            duration_minutes INTEGER DEFAULT 60,
            end_time TIMESTAMP NOT NULL,
            price DECIMAL(10, 2) NOT NULL,
            max_students INTEGER DEFAULT 1,
            current_students INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT TRUE,
            is_bookable BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("[OK] Created sessions table")

    # ------------------------------------------------------------------
    # BASE INDEXES (SESSIONS)
    # ------------------------------------------------------------------
    cursor.execute("CREATE INDEX idx_sessions_active ON sessions(is_active)")
    cursor.execute("CREATE INDEX idx_sessions_start_time ON sessions(start_time)")
    cursor.execute("CREATE INDEX idx_sessions_subject_grade ON sessions(subject, grade)")
    cursor.execute("CREATE INDEX idx_sessions_future ON sessions(start_time) WHERE start_time > '2024-01-01'")

    # ------------------------------------------------------------------
    # CREATE BOOKINGS TABLE
    # ------------------------------------------------------------------
    print("\nCreating bookings table...")
    cursor.execute("""
        CREATE TABLE bookings (
            id SERIAL PRIMARY KEY,
            session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
            student_name VARCHAR NOT NULL,
            student_email VARCHAR NOT NULL,
            student_phone VARCHAR,
            amount DECIMAL(10, 2) NOT NULL,
            currency VARCHAR DEFAULT 'ZAR',
            booking_status VARCHAR DEFAULT 'PENDING',
            payment_status VARCHAR DEFAULT 'PENDING',
            payment_reference VARCHAR,
            merchant_order_id VARCHAR,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            paid_at TIMESTAMP
        )
    """)
    print("[OK] Created bookings table")

    # ------------------------------------------------------------------
    # BASE INDEXES (BOOKINGS)
    # ------------------------------------------------------------------
    cursor.execute("CREATE INDEX idx_bookings_session ON bookings(session_id)")
    cursor.execute("CREATE INDEX idx_bookings_email ON bookings(student_email)")
    cursor.execute("CREATE INDEX idx_bookings_status ON bookings(booking_status, payment_status)")
    cursor.execute("CREATE INDEX idx_bookings_session_status ON bookings(session_id, booking_status)")

    # ------------------------------------------------------------------
    # INSERT SAMPLE DATA
    # ------------------------------------------------------------------
    print("\nInserting sample data...")

    today = datetime.now()

    sessions_sql = """
        INSERT INTO sessions
        (subject, grade, session_type, tutor_name, start_time,
         duration_minutes, end_time, price,
         max_students, current_students, is_active, is_bookable)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """

    sample_sessions = []

    # Next Sunday
    days_until_sunday = (6 - today.weekday()) % 7
    next_sunday = today + timedelta(days=days_until_sunday)

    # Group sessions (Sunday)
    for hour in [9, 11, 14]:
        start = next_sunday.replace(hour=hour, minute=0, second=0, microsecond=0)
        sample_sessions.append((
            "Mathematics", "10", "group", "Amanda Motaung",
            start, 60, start + timedelta(minutes=60),
            500.00, 15, 5, True, True
        ))

    for hour in [10, 13]:
        start = next_sunday.replace(hour=hour, minute=0, second=0, microsecond=0)
        sample_sessions.append((
            "Physical Sciences", "11", "group", "Amanda Motaung",
            start, 60, start + timedelta(minutes=60),
            500.00, 15, 8, True, True
        ))

    # Private sessions (weekdays)
    for day in range(1, 4):
        for hour in [15, 16, 17]:
            start = today.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(days=day)
            if start.weekday() >= 5:
                continue

            subject = "Mathematics" if hour % 2 == 0 else "Physical Sciences"
            sample_sessions.append((
                subject, "12", "private", "Amanda Motaung",
                start, 60, start + timedelta(minutes=60),
                200.00, 1, 0, True, True
            ))

    session_ids = []
    for session in sample_sessions:
        cursor.execute(sessions_sql, session)
        session_ids.append(cursor.fetchone()[0])

    print(f"[OK] Inserted {len(session_ids)} sessions")

    # Insert bookings
    bookings_sql = """
        INSERT INTO bookings
        (session_id, student_name, student_email, student_phone,
         amount, booking_status, payment_status,
         payment_reference, merchant_order_id, created_at, paid_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    for i, session_id in enumerate(session_ids[:3]):
        cursor.execute(bookings_sql, (
            session_id,
            f"Student {i + 1}",
            f"student{i + 1}@example.com",
            f"+27123{i:06d}",
            500.00 if i < 2 else 200.00,
            "CONFIRMED",
            "COMPLETE",
            f"PAY{i:08d}",
            f"ORDER{i:08d}",
            today - timedelta(days=i + 1),
            today - timedelta(days=i + 1)
        ))

    print("[OK] Inserted bookings")

    # ------------------------------------------------------------------
    # SUMMARY
    # ------------------------------------------------------------------
    cursor.execute("SELECT COUNT(*) FROM sessions")
    total_sessions = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bookings")
    total_bookings = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM sessions
        WHERE is_active = true
          AND is_bookable = true
          AND start_time > NOW()
          AND current_students < max_students
    """)
    available_sessions = cursor.fetchone()[0]

    print("\n" + "=" * 70)
    print("DATABASE SUMMARY")
    print("=" * 70)
    print(f"Total sessions: {total_sessions}")
    print(f"Available sessions: {available_sessions}")
    print(f"Total bookings: {total_bookings}")

    cursor.close()
    conn.close()

    print("\n" + "=" * 70)
    print("SETUP COMPLETE!")
    print("=" * 70)

except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()
