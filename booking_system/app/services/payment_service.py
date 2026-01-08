"""
PayFast Payment Service Integration
Handles payment processing, callbacks, and status updates.
"""
import hashlib
import urllib.parse
import requests
from datetime import datetime
from typing import Dict, Optional, Any
import os
from dotenv import load_dotenv

load_dotenv()

class PayFastService:
    """PayFast payment gateway integration."""
    
    def __init__(self):
        self.merchant_id = os.getenv("PAYFAST_MERCHANT_ID", "10000100")
        self.merchant_key = os.getenv("PAYFAST_MERCHANT_KEY", "46f0cd694581a")
        self.passphrase = os.getenv("PAYFAST_PASSPHRASE", "jt7NOE43FZPn")
        self.sandbox = os.getenv("PAYFAST_SANDBOX", "true").lower() == "true"
        
        if self.sandbox:
            self.base_url = "https://sandbox.payfast.co.za"
        else:
            self.base_url = "https://www.payfast.co.za"
    
    def generate_payment_data(self, booking_data: Dict) -> Dict:
        """
        Generate payment data for PayFast.
        
        Args:
            booking_data: Dictionary containing booking information
            
        Returns:
            Dictionary with payment parameters
        """
        # Generate unique payment reference
        payment_reference = f"TUT{datetime.now().strftime('%Y%m%d%H%M%S')}{booking_data.get('id', 0):06d}"
        
        # Basic payment data
        data = {
            'merchant_id': self.merchant_id,
            'merchant_key': self.merchant_key,
            'return_url': f"http://localhost:8000/api/v1/payments/success",
            'cancel_url': f"http://localhost:8000/api/v1/payments/cancel",
            'notify_url': f"http://localhost:8000/api/v1/payments/notify",
            
            # Buyer details
            'name_first': booking_data.get('student_name', '').split()[0] if booking_data.get('student_name') else '',
            'name_last': ' '.join(booking_data.get('student_name', '').split()[1:]) if booking_data.get('student_name') else '',
            'email_address': booking_data.get('student_email', ''),
            'cell_number': booking_data.get('student_phone', ''),
            
            # Transaction details
            'm_payment_id': str(booking_data.get('id', '')),
            'amount': str(booking_data.get('amount', 0)),
            'item_name': f"Tutoring Session - {booking_data.get('session_type', '')}",
            'item_description': f"{booking_data.get('subject', '')} Grade {booking_data.get('grade', '')}",
            
            # Custom data for callback
            'custom_int1': booking_data.get('id', 0),
            'custom_str1': booking_data.get('session_type', ''),
            
            # Security
            'signature': ''
        }
        
        # Generate signature
        data['signature'] = self._generate_signature(data)
        
        return data
    
    def _generate_signature(self, data: Dict) -> str:
        """
        Generate MD5 signature for PayFast.
        
        Args:
            data: Payment data dictionary
            
        Returns:
            MD5 signature string
        """
        # Remove empty values and signature itself
        pf_output = []
        for key in sorted(data.keys()):
            if data[key] and key != 'signature':
                pf_output.append(f"{key}={urllib.parse.quote_plus(str(data[key]))}")
        
        pf_param_string = '&'.join(pf_output)
        
        # Add passphrase if it exists
        if self.passphrase:
            pf_param_string += f"&passphrase={urllib.parse.quote_plus(self.passphrase)}"
        
        # Generate MD5 hash
        return hashlib.md5(pf_param_string.encode()).hexdigest()
    
    def validate_signature(self, data: Dict) -> bool:
        """
        Validate PayFast callback signature.
        
        Args:
            data: Payment callback data
            
        Returns:
            True if signature is valid
        """
        # Get signature from data
        received_signature = data.get('signature', '')
        
        # Generate our own signature
        calculated_signature = self._generate_signature(data)
        
        return received_signature == calculated_signature
    
    def verify_payment_status(self, pf_payment_id: str) -> Dict:
        """
        Verify payment status with PayFast API.
        
        Args:
            pf_payment_id: PayFast payment ID
            
        Returns:
            Dictionary with verification result
        """
        url = f"{self.base_url}/eng/query/validate"
        
        data = {
            'merchant_id': self.merchant_id,
            'merchant_key': self.merchant_key,
            'passphrase': self.passphrase,
            'pf_payment_id': pf_payment_id
        }
        
        try:
            response = requests.post(url, data=data, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {'status': 'error', 'message': str(e)}
    
    def create_payment_url(self, booking_data: Dict) -> str:
        """
        Create payment URL for redirect.
        
        Args:
            booking_data: Booking information
            
        Returns:
            PayFast payment URL
        """
        payment_data = self.generate_payment_data(booking_data)
        
        # Build query string
        query_params = []
        for key, value in payment_data.items():
            if value:
                query_params.append(f"{key}={urllib.parse.quote_plus(str(value))}")
        
        query_string = '&'.join(query_params)
        return f"{self.base_url}/eng/process?{query_string}"
    
    def process_notification(self, notification_data: Dict) -> Dict:
        """
        Process PayFast ITN (Instant Transaction Notification).
        
        Args:
            notification_data: ITN data from PayFast
            
        Returns:
            Processed result
        """
        # Validate signature
        if not self.validate_signature(notification_data):
            return {'status': 'error', 'message': 'Invalid signature'}
        
        # Get payment status
        payment_status = notification_data.get('payment_status', '').upper()
        m_payment_id = notification_data.get('m_payment_id', '')
        
        result = {
            'status': 'success',
            'payment_status': payment_status,
            'booking_id': m_payment_id,
            'pf_payment_id': notification_data.get('pf_payment_id', ''),
            'amount_gross': notification_data.get('amount_gross', ''),
            'amount_fee': notification_data.get('amount_fee', ''),
            'amount_net': notification_data.get('amount_net', ''),
            'transaction_date': notification_data.get('billing_date', ''),
            'raw_data': notification_data
        }
        
        return result

# Singleton instance
payfast_service = PayFastService()
