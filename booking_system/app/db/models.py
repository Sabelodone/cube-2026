# app/db/models.py - Updated with correct Index syntax
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Enum as SQLEnum, Text, Index, text
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class BookingStatus(enum.Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"

class PaymentStatus(enum.Enum):
    PENDING = "PENDING"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"

class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Fixed subjects as per your requirement
    subject = Column(String, nullable=False, index=True)  # "Mathematics" or "Physical Sciences"
    
    # Fixed grades as per your requirement
    grade = Column(String, nullable=False, index=True)  # "10", "11", "12"
    
    # Session type: "group" (Sunday) or "private" (Weekdays)
    session_type = Column(String, nullable=False, index=True)
    
    # Fixed tutor as per your requirement
    tutor_name = Column(String, default="Amanda Motaung", nullable=False)
    
    # Session timing
    start_time = Column(DateTime, nullable=False, index=True)
    duration_minutes = Column(Integer, default=60)  # 60 minutes for all sessions
    end_time = Column(DateTime, nullable=False)
    
    # Pricing
    price = Column(Float, nullable=False)  # Group: R500, Private: R200
    
    # Capacity
    max_students = Column(Integer, default=1)  # Private: 1, Group: 15
    current_students = Column(Integer, default=0)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    is_bookable = Column(Boolean, default=True)  # For admin to disable specific sessions
    
    # Relationships
    bookings = relationship("Booking", back_populates="session", cascade="all, delete-orphan")
    
    # Computed property
    @property
    def spots_left(self):
        return self.max_students - self.current_students
    
    @property
    def is_available(self):
        return self.is_active and self.is_bookable and self.spots_left > 0
    
    # FIXED: Correct Index syntax - remove the .where() method
    __table_args__ = (
        Index('idx_session_available', 'is_active', 'is_bookable', 'start_time', 'session_type'),
        Index('idx_session_subject_grade', 'subject', 'grade', 'session_type'),
        Index('idx_session_future', 'start_time'),
        # If you need a conditional index, create it manually in PostgreSQL
        # The conditional part will be handled in your queries
    )
    
    def __repr__(self):
        return f"<Session {self.id}: {self.subject} Grade {self.grade} ({self.session_type})>"

class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False, index=True)
    
    # Student information
    student_name = Column(String, nullable=False)
    student_email = Column(String, nullable=False, index=True)
    student_phone = Column(String)
    
    # Payment information
    amount = Column(Float, nullable=False)
    currency = Column(String, default="ZAR")
    
    # Status fields
    booking_status = Column(String, default=BookingStatus.PENDING, index=True)
    payment_status = Column(String, default=PaymentStatus.PENDING, index=True)
    
    # Payment reference
    payment_reference = Column(String)
    merchant_order_id = Column(String, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now, index=True)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    paid_at = Column(DateTime)
    
    # Relationships
    session = relationship("Session", back_populates="bookings")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_booking_status', 'booking_status', 'payment_status'),
        Index('idx_booking_email_status', 'student_email', 'booking_status'),
    )
    
    def __repr__(self):
        return f"<Booking {self.id}: {self.student_name} - {self.booking_status.value}>"