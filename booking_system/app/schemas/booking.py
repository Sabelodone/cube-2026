# app/schemas/booking.py
from pydantic import BaseModel, EmailStr, validator, Field, model_validator, field_validator
from datetime import datetime
from typing import Optional, Any
from enum import Enum

class BookingStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"
    
    @classmethod
    def _missing_(cls, value):
        """Allow case-insensitive lookup"""
        if isinstance(value, str):
            for member in cls:
                if member.value.lower() == value.lower():
                    return member
        return None

class PaymentStatus(str, Enum):
    PENDING = "PENDING"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"
    
    @classmethod
    def _missing_(cls, value):
        """Allow case-insensitive lookup"""
        if isinstance(value, str):
            for member in cls:
                if member.value.lower() == value.lower():
                    return member
        return None

class BookingBase(BaseModel):
    session_id: int
    student_name: str
    student_email: EmailStr
    student_phone: Optional[str] = None
    # Note: grade and subject are NOT included here - they come from session

class BookingCreate(BookingBase):
    # Allow grade and subject as optional, but they'll be ignored if provided
    grade: Optional[int] = None  # Optional, will be overridden by session grade
    subject: Optional[str] = None  # Optional, will be overridden by session subject
    
    @validator('student_phone')
    def validate_phone(cls, v):
        """Validate South African phone number format"""
        if v:
            # Remove any spaces or special characters
            v = v.replace(" ", "").replace("-", "")
            if not v.startswith('+27'):
                raise ValueError('Phone number must start with +27 for South Africa')
            if len(v) < 12:
                raise ValueError('Phone number must be at least 12 characters including +27')
        return v

class BookingResponse(BaseModel):
    id: int
    session_id: int
    student_name: str
    student_email: EmailStr
    student_phone: Optional[str] = None
    
    # These come from session (auto-filled)
    student_grade: Optional[int] = None
    student_subject: Optional[str] = None
    
    # For backward compatibility (aliases)
    grade: Optional[int] = Field(None, alias="grade")
    subject: Optional[str] = Field(None, alias="subject")
    
    amount: float
    currency: str
    booking_status: BookingStatus
    payment_status: PaymentStatus
    payment_reference: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    paid_at: Optional[datetime] = None
    
    @field_validator('booking_status', 'payment_status', mode='before')
    @classmethod
    def normalize_status(cls, v):
        """Convert any case to uppercase before validation"""
        if isinstance(v, str):
            return v.upper()
        return v
    
    @model_validator(mode='before')
    @classmethod
    def populate_alias_fields(cls, data: Any) -> Any:
        """Populate alias fields from primary fields if not provided"""
        if isinstance(data, dict):
            # If grade/subject not provided but student_grade/student_subject exist
            if 'grade' not in data and 'student_grade' in data:
                data['grade'] = data['student_grade']
            if 'subject' not in data and 'student_subject' in data:
                data['subject'] = data['student_subject']
            
            # Also handle the reverse if needed
            if 'student_grade' not in data and 'grade' in data:
                data['student_grade'] = data['grade']
            if 'student_subject' not in data and 'subject' in data:
                data['student_subject'] = data['subject']
        
        return data
    
    model_config = {
        "from_attributes": True,
        "populate_by_name": True  # Allows using alias names during population
    }

class PaymentRequest(BaseModel):
    booking_id: int
    return_url: str  # Where to redirect after payment
    cancel_url: str  # Where to redirect if cancelled

class PaymentResponse(BaseModel):
    payment_url: str
    payment_id: str
    booking_id: int

class PaymentCallback(BaseModel):
    payment_status: str
    merchant_order_id: str
    payment_id: str
    amount_gross: float
    amount_fee: Optional[float] = None
    amount_net: Optional[float] = None