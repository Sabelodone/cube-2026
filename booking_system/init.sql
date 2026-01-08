-- Initialize database
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create tables (if they don't exist)
CREATE TABLE IF NOT EXISTS sessions (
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
);

CREATE TABLE IF NOT EXISTS bookings (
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
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_sessions_active ON sessions(is_active);
CREATE INDEX IF NOT EXISTS idx_sessions_start_time ON sessions(start_time);
CREATE INDEX IF NOT EXISTS idx_sessions_subject_grade ON sessions(subject, grade);
CREATE INDEX IF NOT EXISTS idx_bookings_session ON bookings(session_id);
CREATE INDEX IF NOT EXISTS idx_bookings_email ON bookings(student_email);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(booking_status, payment_status);

-- Create performance indexes
CREATE INDEX IF NOT EXISTS idx_sessions_availability 
ON sessions(is_active, is_bookable, start_time)
WHERE is_active = true
  AND is_bookable = true
  AND start_time > NOW();

CREATE INDEX IF NOT EXISTS idx_sessions_capacity
ON sessions(current_students, max_students)
WHERE current_students < max_students;

CREATE INDEX IF NOT EXISTS idx_sessions_sunday_group
ON sessions(session_type, start_time)
WHERE session_type = 'group'
  AND EXTRACT(DOW FROM start_time) = 0;

CREATE INDEX IF NOT EXISTS idx_bookings_session_status
ON bookings(session_id, booking_status);

-- Prevent duplicate active bookings per student
CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_booking
ON bookings(session_id, student_email)
WHERE booking_status IN ('PENDING', 'PAID', 'CONFIRMED');
