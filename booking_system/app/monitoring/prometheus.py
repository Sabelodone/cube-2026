# app/monitoring/prometheus.py
from prometheus_client import Counter, Histogram, Gauge
import time

# Metrics
REQUESTS = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration', ['endpoint'])
ACTIVE_SESSIONS = Gauge('active_sessions_total', 'Total active sessions')
AVAILABLE_SPOTS = Gauge('available_spots_total', 'Total available spots')
BOOKINGS = Counter('bookings_total', 'Total bookings made')
FAILED_BOOKINGS = Counter('failed_bookings_total', 'Total failed bookings')

def track_request(method, endpoint, status_code):
    """Track HTTP request"""
    REQUESTS.labels(method=method, endpoint=endpoint, status=status_code).inc()

def track_request_duration(endpoint, duration):
    """Track request duration"""
    REQUEST_DURATION.labels(endpoint=endpoint).observe(duration)

def update_session_metrics(db):
    """Update session metrics"""
    from app.db.models import Session
    from sqlalchemy import func
    
    active = db.query(func.count(Session.id)).filter(
        Session.is_active == True,
        Session.start_time > func.now()
    ).scalar()
    
    available = db.query(func.sum(Session.max_students - Session.current_students)).filter(
        Session.is_active == True,
        Session.start_time > func.now()
    ).scalar() or 0
    
    ACTIVE_SESSIONS.set(active)
    AVAILABLE_SPOTS.set(available)

def track_booking(success=True):
    """Track booking attempt"""
    if success:
        BOOKINGS.inc()
    else:
        FAILED_BOOKINGS.inc()
        