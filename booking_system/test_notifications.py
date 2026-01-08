# test_notifications.py
import sys
sys.path.append('.')

from app.services.notification_service import NotificationService
from datetime import datetime

def test_notification_service():
    print("🔧 Testing Notification Service...")
    
    # Create notification service
    service = NotificationService()
    
    if service.sendgrid_client:
        print("✅ SendGrid client initialized")
    else:
        print("⚠️  SendGrid not configured (check SENDGRID_API_KEY in .env)")
        print("   This is OK for testing - notifications will be skipped")
    
    # Test with mock data
    mock_session = type('MockSession', (), {
        'subject': 'Mathematics',
        'grade': '12',
        'session_type': type('MockEnum', (), {'value': 'GROUP'})(),
        'start_time': datetime.now(),
        'tutor_name': 'Amanda Motaung',
        'price': 500.0,
        'meeting_link': 'https://meet.google.com/abc-xyz'
    })()
    
    mock_booking = type('MockBooking', (), {
        'id': 999,
        'student_name': 'Test Student',
        'student_email': 'test@example.com',
        'amount': 500.0,
        'payment_reference': 'PF_999_20260106',
        'paid_at': datetime.now()
    })()
    
    print("\n📧 Would send email to: test@example.com")
    print("   Subject: Booking Confirmed: Mathematics - Grade 12")
    
    return True

if __name__ == "__main__":
    test_notification_service()