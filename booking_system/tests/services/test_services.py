"""
Service layer tests.
"""
import pytest
from datetime import datetime, timedelta

from app.services.session_service import (
    get_available_sessions,
    get_session_by_id,
    create_session,
    update_session,
    delete_session
)
from app.services.booking_service import (
    create_booking,
    get_booking,
    confirm_booking,
    update_booking_status
)
from app.db.models import Session as SessionModel, Booking

def test_get_available_sessions_service(db):
    """Test session service."""
    # Create a test session
    test_session = SessionModel(
        subject="Mathematics",
        grade="10",
        session_type="private",
        tutor_name="Amanda Motaung",
        start_time=datetime.now() + timedelta(days=1),
        end_time=datetime.now() + timedelta(days=1, hours=1),
        price=200.00,
        max_students=1,
        current_students=0,
        is_active=True,
        is_bookable=True
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)
    
    # Test getting available sessions
    sessions = get_available_sessions(db)
    assert isinstance(sessions, list)
    
    if sessions:
        session = sessions[0]
        assert hasattr(session, 'subject')
        assert hasattr(session, 'grade')
        assert hasattr(session, 'spots_left')

def test_get_session_by_id_service(db):
    """Test getting session by ID."""
    # Create a test session
    test_session = SessionModel(
        subject="Physical Sciences",
        grade="11",
        session_type="group",
        tutor_name="Amanda Motaung",
        start_time=datetime.now() + timedelta(days=2),
        end_time=datetime.now() + timedelta(days=2, hours=1),
        price=500.00,
        max_students=15,
        current_students=5,
        is_active=True,
        is_bookable=True
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)
    
    # Get the session
    session = get_session_by_id(db, test_session.id)
    assert session is not None
    assert session.subject == "Physical Sciences"
    assert session.grade == "11"
    assert session.spots_left == 10

def test_create_booking_service(db):
    """Test booking service."""
    # Create a test session first
    test_session = SessionModel(
        subject="Mathematics",
        grade="12",
        session_type="private",
        tutor_name="Amanda Motaung",
        start_time=datetime.now() + timedelta(days=3),
        end_time=datetime.now() + timedelta(days=3, hours=1),
        price=200.00,
        max_students=1,
        current_students=0,
        is_active=True,
        is_bookable=True
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)
    
    # Create booking
    booking_data = {
        "session_id": test_session.id,
        "student_name": "Service Test",
        "student_email": "service@example.com",
        "student_phone": "+27820000003",
        "amount": 200.00
    }
    
    booking = create_booking(db, booking_data)
    assert booking is not None
    assert booking.student_email == "service@example.com"
    assert booking.booking_status == "PENDING"
    assert booking.payment_status == "PENDING"
    
    # Verify session capacity updated
    db.refresh(test_session)
    assert test_session.current_students == 1

def test_confirm_booking_service(db):
    """Test booking confirmation service."""
    # Create test session and booking
    test_session = SessionModel(
        subject="Mathematics",
        grade="10",
        session_type="private",
        tutor_name="Amanda Motaung",
        start_time=datetime.now() + timedelta(days=4),
        end_time=datetime.now() + timedelta(days=4, hours=1),
        price=200.00,
        max_students=1,
        current_students=0,
        is_active=True,
        is_bookable=True
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)
    
    booking_data = {
        "session_id": test_session.id,
        "student_name": "Confirm Service Test",
        "student_email": "confirm_service@example.com",
        "student_phone": "+27820000004",
        "amount": 200.00
    }
    
    booking = create_booking(db, booking_data)
    
    # Confirm booking
    confirmed_booking = confirm_booking(db, booking.id)
    assert confirmed_booking is not None
    assert confirmed_booking.booking_status == "CONFIRMED"

def test_booking_status_updates(db):
    """Test booking status updates."""
    # Create test session and booking
    test_session = SessionModel(
        subject="Physical Sciences",
        grade="11",
        session_type="group",
        tutor_name="Amanda Motaung",
        start_time=datetime.now() + timedelta(days=5),
        end_time=datetime.now() + timedelta(days=5, hours=1),
        price=500.00,
        max_students=15,
        current_students=0,
        is_active=True,
        is_bookable=True
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)
    
    booking_data = {
        "session_id": test_session.id,
        "student_name": "Status Test",
        "student_email": "status@example.com",
        "student_phone": "+27820000005",
        "amount": 500.00
    }
    
    booking = create_booking(db, booking_data)
    
    # Update to PAID
    update_booking_status(db, booking.id, "PAID")
    db.refresh(booking)
    assert booking.booking_status == "PAID"
    
    # Update to CANCELLED
    update_booking_status(db, booking.id, "CANCELLED")
    db.refresh(booking)
    assert booking.booking_status == "CANCELLED"
    
    # Verify session capacity decreased
    db.refresh(test_session)
    assert test_session.current_students == 0

def test_session_creation_service(db):
    """Test session creation service."""
    session_data = {
        "subject": "Mathematics",
        "grade": "12",
        "session_type": "private",
        "tutor_name": "Amanda Motaung",
        "start_time": datetime.now() + timedelta(days=6),
        "duration_minutes": 60,
        "price": 200.00,
        "max_students": 1
    }
    
    session = create_session(db, session_data)
    assert session is not None
    assert session.subject == "Mathematics"
    assert session.grade == "12"
    assert session.price == 200.00
    assert session.spots_left == 1

def test_session_update_service(db):
    """Test session update service."""
    # Create a test session
    test_session = SessionModel(
        subject="Mathematics",
        grade="10",
        session_type="private",
        tutor_name="Amanda Motaung",
        start_time=datetime.now() + timedelta(days=7),
        end_time=datetime.now() + timedelta(days=7, hours=1),
        price=200.00,
        max_students=1,
        current_students=0,
        is_active=True,
        is_bookable=True
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)
    
    # Update the session
    update_data = {
        "price": 250.00,
        "max_students": 2
    }
    
    updated_session = update_session(db, test_session.id, update_data)
    assert updated_session is not None
    assert updated_session.price == 250.00
    assert updated_session.max_students == 2
    assert updated_session.spots_left == 2
