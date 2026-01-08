import sendgrid
from sendgrid.helpers.mail import Mail, Content
from typing import Optional, Dict, Any
from datetime import datetime
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        self.sendgrid_client = None
        if settings.SENDGRID_API_KEY:
            try:
                self.sendgrid_client = sendgrid.SendGridAPIClient(
                    api_key=settings.SENDGRID_API_KEY
                )
                logger.info("SendGrid client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize SendGrid client: {e}")
                self.sendgrid_client = None
        else:
            logger.warning("SENDGRID_API_KEY not set - email notifications disabled")
    
    def send_booking_confirmation(self, user_email: str, user_name: str, 
                                 session, booking) -> bool:
        """Send booking confirmation email"""
        if not self.sendgrid_client:
            logger.warning(f"Email not sent - SendGrid client not available")
            return False
        
        try:
            # Format session date
            session_time = session.start_time.strftime('%d %B %Y, %I:%M %p')
            
            subject = f"🎓 Booking Confirmed: {session.subject} - Grade {session.grade}"
            
            # Check if it's a group or private session
            session_type = session.session_type.value if hasattr(session.session_type, 'value') else str(session.session_type)
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                    .content {{ padding: 30px; background: #f8f9fa; border-radius: 0 0 10px 10px; }}
                    .booking-details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #667eea; }}
                    .button {{ display: inline-block; padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; font-weight: bold; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; font-size: 12px; color: #666; }}
                    .badge {{ display: inline-block; padding: 4px 12px; background: #d4edda; color: #155724; border-radius: 20px; font-size: 12px; font-weight: bold; margin-left: 10px; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>Booking Confirmed! 🎉</h1>
                    <p>Thank you for booking with CUBE Tutoring</p>
                </div>
                
                <div class="content">
                    <p>Hi <strong>{user_name}</strong>,</p>
                    <p>Your tutoring session has been successfully booked and confirmed. Here are your session details:</p>
                    
                    <div class="booking-details">
                        <h3>📚 Session Information</h3>
                        <p><strong>Subject:</strong> {session.subject}</p>
                        <p><strong>Grade:</strong> {session.grade}</p>
                        <p><strong>Session Type:</strong> {session_type.title()} <span class="badge">PAID</span></p>
                        <p><strong>Date & Time:</strong> {session_time}</p>
                        <p><strong>Duration:</strong> 1 hour</p>
                        <p><strong>Tutor:</strong> {session.tutor_name}</p>
                        
                        <h3 style="margin-top: 25px;">💰 Payment Details</h3>
                        <p><strong>Amount Paid:</strong> R{session.price}</p>
                        <p><strong>Payment Reference:</strong> {booking.payment_reference}</p>
                        <p><strong>Payment Date:</strong> {booking.paid_at.strftime('%d %B %Y, %I:%M %p') if booking.paid_at else 'Pending'}</p>
                        <p><strong>Booking ID:</strong> {booking.id}</p>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <h3>📍 How to Join</h3>
                        <p>Please join the session 5 minutes before the scheduled time.</p>
                        <p>Look out for a separate email with the meeting link.</p>
                    </div>
                    
                    <div style="background: #e8f4fd; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        <h4>💡 Important Notes:</h4>
                        <ul>
                            <li>Ensure you have a stable internet connection</li>
                            <li>Have your questions and materials ready</li>
                            <li>Test your audio and video before joining</li>
                            <li>Contact support if you encounter any issues</li>
                        </ul>
                    </div>
                    
                    <div style="text-align: center; margin-top: 30px;">
                        <a href="{settings.FRONTEND_URL}/dashboard/bookings" class="button">View My Bookings</a>
                    </div>
                </div>
                
                <div class="footer">
                    <p>Need help? Contact our support team at <a href="mailto:support@cubetutoring.co.za">support@cubetutoring.co.za</a></p>
                    <p>This is an automated message, please do not reply to this email.</p>
                    <p>© {datetime.now().year} CUBE Tutoring. All rights reserved.</p>
                </div>
            </body>
            </html>
            """
            
            message = Mail(
                from_email=settings.EMAIL_FROM,
                to_emails=user_email,
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.sendgrid_client.send(message)
            logger.info(f"Booking confirmation email sent to {user_email}, status: {response.status_code}")
            return response.status_code >= 200 and response.status_code < 300
            
        except Exception as e:
            logger.error(f"Failed to send booking confirmation email to {user_email}: {e}")
            return False
    
    def send_payment_failed_notification(self, user_email: str, user_name: str, 
                                        booking, error_message: str = "") -> bool:
        """Send payment failed notification"""
        if not self.sendgrid_client:
            return False
        
        try:
            subject = "⚠️ Payment Failed - Booking Not Confirmed"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Payment Failed ⚠️</h2>
                <p>Hi {user_name},</p>
                <p>We were unable to process your payment for the tutoring session.</p>
                
                <div style="background: #f8d7da; padding: 15px; border-radius: 8px; margin: 20px 0;">
                    <h3>Booking Details</h3>
                    <p><strong>Booking ID:</strong> {booking.id}</p>
                    <p><strong>Amount:</strong> R{booking.amount}</p>
                    <p><strong>Error:</strong> {error_message or 'Payment processing failed'}</p>
                </div>
                
                <p>Please try again or contact support if the issue persists.</p>
                
                <a href="{settings.FRONTEND_URL}/sessions" style="display: inline-block; padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 5px;">Try Again</a>
                
                <p style="margin-top: 30px; color: #666; font-size: 12px;">
                    Need help? Contact support at {settings.SUPPORT_EMAIL}
                </p>
            </body>
            </html>
            """
            
            message = Mail(
                from_email=settings.EMAIL_FROM,
                to_emails=user_email,
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.sendgrid_client.send(message)
            logger.info(f"Payment failed email sent to {user_email}")
            return response.status_code >= 200 and response.status_code < 300
            
        except Exception as e:
            logger.error(f"Failed to send payment failed email: {e}")
            return False
    
    def send_admin_notification(self, booking, session) -> bool:
        """Send notification to admin about new booking"""
        if not self.sendgrid_client or not settings.ADMIN_EMAIL:
            return False
        
        try:
            subject = f"📊 New Booking: {session.subject} - Grade {session.grade}"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>New Booking Received</h2>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
                    <h3>Booking Details</h3>
                    <p><strong>Booking ID:</strong> {booking.id}</p>
                    <p><strong>Student:</strong> {booking.student_name}</p>
                    <p><strong>Email:</strong> {booking.student_email}</p>
                    <p><strong>Phone:</strong> {booking.student_phone or 'Not provided'}</p>
                    <p><strong>Amount:</strong> R{booking.amount}</p>
                    <p><strong>Payment Status:</strong> {booking.payment_status.value if booking.payment_status else 'Unknown'}</p>
                    <p><strong>Paid at:</strong> {booking.paid_at.strftime('%Y-%m-%d %H:%M:%S') if booking.paid_at else 'Not paid'}</p>
                    
                    <h3 style="margin-top: 20px;">Session Details</h3>
                    <p><strong>Subject:</strong> {session.subject}</p>
                    <p><strong>Grade:</strong> {session.grade}</p>
                    <p><strong>Tutor:</strong> {session.tutor_name}</p>
                    <p><strong>Date:</strong> {session.start_time.strftime('%d %B %Y, %H:%M')}</p>
                </div>
                
                <p>View booking in admin panel:</p>
                <a href="{settings.BACKEND_URL}/admin/bookings/{booking.id}" style="padding: 10px 15px; background: #28a745; color: white; text-decoration: none; border-radius: 5px;">View Booking</a>
            </body>
            </html>
            """
            
            message = Mail(
                from_email=settings.EMAIL_FROM,
                to_emails=settings.ADMIN_EMAIL,
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.sendgrid_client.send(message)
            logger.info(f"Admin notification sent for booking {booking.id}")
            return response.status_code >= 200 and response.status_code < 300
            
        except Exception as e:
            logger.error(f"Failed to send admin notification: {e}")
            return False