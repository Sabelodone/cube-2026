from datetime import datetime, date
from typing import Union

def format_datetime(dt: Union[datetime, date]) -> str:
    """Format datetime to readable string"""
    if isinstance(dt, datetime):
        return dt.strftime("%Y-%m-%d %H:%M")
    elif isinstance(dt, date):
        return dt.strftime("%Y-%m-%d")
    return str(dt)

def calculate_spots_left(max_students: int, current_students: int) -> int:
    """Calculate available spots"""
    return max(0, max_students - current_students)

def is_session_available(session) -> bool:
    """Check if session is available for booking"""
    now = datetime.now()
    return (
        session.is_active and
        session.start_time > now and
        session.current_students < session.max_students
    )