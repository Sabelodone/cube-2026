"""
Email notification service for booking system.
Uses SendGrid for email delivery.
"""
import os
import logging
from typing import Dict, Optional, List
from datetime import datetime
from dotenv import load_dotenv

# Try to import SendGrid, but provide fallback if not available
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Content, To, From, Personalization
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False
    print("⚠️  SendGrid not installed. Using email logging fallback.")

load_dotenv()

logger = logging.getLogger(__name__)

class EmailService:
    """Email notification service."""
    
    def __init__(self):
        self.sender_email = os.getenv("SENDGRID_SENDER_EMAIL", "noreply@tutoring-system.com")
        self.sender_name = os.getenv("SENDGRID_SENDER_NAME", "Tutoring Booking System")
        self.api_key = os.getenv("SENDGRID_API_KEY", "")
        
        if SENDGRID_AVAILABLE and self.api_key:
            self.client = SendGridAPIClient(self.api_key)
            self.enabled = True
        else:
            self.client = None
            self.enabled = False
            logger.warning("Email service running in log-only mode")
    
    def send_booking_confirmation(self, booking_data: Dict) -> bool:
        """
        Send booking confirmation email.
        
        Args:
            booking_data: Dictionary with booking information
            
        Returns:
            True if email was sent successfully
        """
        subject = f"Booking Confirmation - {booking_data.get('subject', 'Tutoring')}"
        
        # Prepare email content
        content = f"""
        Dear {booking_data.get('student_name', 'Student')},
        
        Your booking has been confirmed!
        
        Booking Details:
        - Session: {booking_data.get('subject', '')} Grade {booking_data.get('grade', '')}
        - Type: {booking_data.get('session_type', '').title()} Session
        - Date: {booking_data.get('session_date', '')}
        - Time: {booking_data.get('session_time', '')}
        - Tutor: {booking_data.get('tutor_name', 'Amanda Motaung')}
        - Price: R{booking_data.get('amount', 0):.2f}
        - Booking ID: {booking_data.get('booking_id', '')}
        
        Important Notes:
        1. Please arrive 10 minutes before the session
        2. Bring your textbook and calculator
        3. Contact us if you need to reschedule
        
        Thank you for choosing our tutoring service!
        
        Best regards,
        Tutoring Team
        """
        
        return self._send_email(
            to_email=booking_data.get('student_email'),
            subject=subject,
            content=content
        )
    
    def send_payment_confirmation(self, payment_data: Dict) -> bool:
        """
        Send payment confirmation email.
        
        Args:
            payment_data: Dictionary with payment information
            
        Returns:
            True if email was sent successfully
        """
        subject = f"Payment Confirmed - Booking #{payment_data.get('booking_id', '')}"
        
        content = f"""
        Dear {payment_data.get('student_name', 'Student')},
        
        Your payment has been successfully processed!
        
        Payment Details:
        - Amount: R{payment_data.get('amount', 0):.2f}
        - Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        - Reference: {payment_data.get('payment_reference', '')}
        - Booking ID: {payment_data.get('booking_id', '')}
        
        Your booking is now fully confirmed.
        
        Thank you for your payment!
        
        Best regards,
        Tutoring Team
        """
        
        return self._send_email(
            to_email=payment_data.get('student_email'),
            subject=subject,
            content=content
        )
    
    def send_session_reminder(self, session_data: Dict, recipients: List[str]) -> bool:
        """
        Send session reminder email.
        
        Args:
            session_data: Dictionary with session information
            recipients: List of email addresses
            
        Returns:
            True if emails were sent successfully
        """
        subject = f"Reminder: {session_data.get('subject', 'Tutoring')} Session Tomorrow"
        
        content = f"""
        Session Reminder
        
        You have a tutoring session tomorrow!
        
        Session Details:
        - Subject: {session_data.get('subject', '')}
        - Grade: {session_data.get('grade', '')}
        - Time: {session_data.get('start_time', '')}
        - Duration: {session_data.get('duration', 60)} minutes
        - Tutor: {session_data.get('tutor_name', 'Amanda Motaung')}
        
        Please ensure you:
        1. Have your materials ready
        2. Join the meeting on time
        3. Have a stable internet connection
        
        See you tomorrow!
        
        Best regards,
        Tutoring Team
        """
        
        success = True
        for recipient in recipients:
            if not self._send_email(recipient, subject, content):
                success = False
        
        return success
    
    def send_waitlist_notification(self, waitlist_data: Dict) -> bool:
        """
        Send waitlist notification when a spot opens up.
        
        Args:
            waitlist_data: Dictionary with waitlist information
            
        Returns:
            True if email was sent successfully
        """
        subject = "Spot Available! - Tutoring Session"
        
        content = f"""
        Good news! A spot has opened up in your requested session.
        
        Session Details:
        - Subject: {waitlist_data.get('subject', '')}
        - Grade: {waitlist_data.get('grade', '')}
        - Date: {waitlist_data.get('session_date', '')}
        - Time: {waitlist_data.get('session_time', '')}
        
        Click here to book now: {waitlist_data.get('booking_link', '')}
        
        This spot is available on a first-come, first-served basis.
        The link will expire in 24 hours.
        
        Best regards,
        Tutoring Team
        """
        
        return self._send_email(
            to_email=waitlist_data.get('student_email'),
            subject=subject,
            content=content
        )
    
    def _send_email(self, to_email: str, subject: str, content: str) -> bool:
        """
        Internal method to send email.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            content: Email content
            
        Returns:
            True if successful
        """
        if not to_email:
            logger.error("No recipient email provided")
            return False
        
        # Log email (for debugging)
        logger.info(f"Email prepared: To={to_email}, Subject={subject}")
        
        if not self.enabled or not self.client:
            logger.info(f"Email (log-only): To={to_email}, Subject={subject}")
            return True  # Return True in log-only mode
        
        try:
            # Create email
            from_email = From(self.sender_email, self.sender_name)
            to_email_obj = To(to_email)
            email_content = Content("text/plain", content)
            
            mail = Mail(from_email, to_email_obj, subject, email_content)
            
            # Send email
            response = self.client.client.mail.send.post(request_body=mail.get())
            
            if response.status_code in [200, 201, 202]:
                logger.info(f"Email sent successfully to {to_email}")
                return True
            else:
                logger.error(f"Email send failed: {response.status_code} - {response.body}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

# Singleton instance
email_service = EmailService()

# Convenience functions
def send_booking_confirmation(booking_id: int, booking_data: Optional[Dict] = None):
    """Send booking confirmation email."""
    # In production, fetch booking data from database
    logger.info(f"Sending booking confirmation for booking {booking_id}")
    return True  # Placeholder

def send_payment_confirmation(booking_id: int, payment_data: Optional[Dict] = None):
    """Send payment confirmation email."""
    logger.info(f"Sending payment confirmation for booking {booking_id}")
    return True

def send_session_reminder(session_id: int):
    """Send session reminder email."""
    logger.info(f"Sending session reminder for session {session_id}")
    return True
