"""
API endpoint tests.
"""
import pytest
from datetime import datetime, timedelta

def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data

def test_get_available_sessions(client):
    """Test available sessions endpoint."""
    response = client.get("/api/v1/sessions/available")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_create_booking(client, db):
    """Test booking creation."""
    # First, get an available session
    sessions_response = client.get("/api/v1/sessions/available")
    sessions = sessions_response.json()
    
    if sessions:
        session = sessions[0]
        
        booking_data = {
            "session_id": session["id"],
            "student_name": "Test Student",
            "student_email": "test@example.com",
            "student_phone": "+27820000000",
            "amount": session["price"]
        }
        
        response = client.post("/api/v1/bookings/", json=booking_data)
        assert response.status_code in [200, 201]
        
        data = response.json()
        assert data["student_email"] == "test@example.com"
        assert "id" in data

def test_booking_confirmation(client, db):
    """Test booking confirmation."""
    # Create a booking first
    sessions_response = client.get("/api/v1/sessions/available")
    sessions = sessions_response.json()
    
    if sessions:
        session = sessions[0]
        
        booking_data = {
            "session_id": session["id"],
            "student_name": "Confirm Test",
            "student_email": "confirm@example.com",
            "student_phone": "+27820000001",
            "amount": session["price"]
        }
        
        booking_response = client.post("/api/v1/bookings/", json=booking_data)
        booking = booking_response.json()
        
        # Confirm the booking
        confirm_response = client.post(f"/api/v1/bookings/{booking['id']}/confirm")
        assert confirm_response.status_code == 200
        
        confirmed_data = confirm_response.json()
        assert confirmed_data["booking_status"] == "CONFIRMED"

def test_rate_limiting(client):
    """Test rate limiting on booking endpoint."""
    booking_data = {
        "session_id": 1,
        "student_name": "Rate Test",
        "student_email": "rate@example.com",
        "student_phone": "+27820000002",
        "amount": 200.00
    }
    
    # Make multiple requests quickly
    responses = []
    for i in range(6):  # Should hit limit at 5
        response = client.post("/api/v1/bookings/", json=booking_data)
        responses.append(response.status_code)
    
    # Should have at least one 429 (Too Many Requests)
    assert 429 in responses

def test_invalid_booking(client):
    """Test booking with invalid data."""
    invalid_data = {
        "session_id": 99999,  # Non-existent session
        "student_name": "",
        "student_email": "invalid-email",
        "amount": -100
    }
    
    response = client.post("/api/v1/bookings/", json=invalid_data)
    assert response.status_code == 400

def test_session_filters(client):
    """Test session filtering."""
    # Test subject filter
    response = client.get("/api/v1/sessions/available?subject=Mathematics")
    assert response.status_code == 200
    sessions = response.json()
    
    if sessions:
        for session in sessions:
            assert session["subject"] == "Mathematics"
    
    # Test grade filter
    response = client.get("/api/v1/sessions/available?grade=10")
    assert response.status_code == 200
    sessions = response.json()
    
    if sessions:
        for session in sessions:
            assert session["grade"] == "10"
    
    # Test session type filter
    response = client.get("/api/v1/sessions/available?session_type=group")
    assert response.status_code == 200
    
    # Test date filter
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    response = client.get(f"/api/v1/sessions/available?date={tomorrow}")
    assert response.status_code == 200
