"""
Redis-based queue system for Sunday session rush.
Handles waitlist and automatic booking when spots open.
"""
import redis
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import asyncio
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class QueueService:
    """Queue service for handling waitlist."""
    
    def __init__(self):
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", 6379))
        redis_password = os.getenv("REDIS_PASSWORD", "")
        redis_db = int(os.getenv("REDIS_DB", 0))
        
        try:
            self.redis_client = redis.Redis(
                host=redis_host,
                port=redis_port,
                password=redis_password if redis_password else None,
                db=redis_db,
                decode_responses=True,
                socket_connect_timeout=5
            )
            # Test connection
            self.redis_client.ping()
            self.connected = True
            logger.info("✅ Redis queue service connected")
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            self.connected = False
            self.redis_client = None
    
    def add_to_waitlist(self, session_id: int, student_data: Dict) -> bool:
        """
        Add student to waitlist for a session.
        
        Args:
            session_id: Session ID
            student_data: Student information
            
        Returns:
            True if added successfully
        """
        if not self.connected:
            return False
        
        try:
            # Create waitlist entry
            entry = {
                'session_id': session_id,
                'student_name': student_data.get('student_name'),
                'student_email': student_data.get('student_email'),
                'student_phone': student_data.get('student_phone'),
                'added_at': datetime.now().isoformat(),
                'notified': False,
                'status': 'WAITING'
            }
            
            # Add to Redis sorted set (score = timestamp for ordering)
            timestamp = datetime.now().timestamp()
            key = f"waitlist:session:{session_id}"
            
            # Store student data in hash
            student_key = f"waitlist:student:{session_id}:{student_data.get('student_email')}"
            self.redis_client.hset(student_key, mapping=entry)
            
            # Add to sorted set for ordering
            self.redis_client.zadd(key, {student_key: timestamp})
            
            logger.info(f"Added {student_data.get('student_email')} to waitlist for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding to waitlist: {e}")
            return False
    
    def get_waitlist_position(self, session_id: int, student_email: str) -> Optional[int]:
        """
        Get student's position in waitlist.
        
        Args:
            session_id: Session ID
            student_email: Student email
            
        Returns:
            Position (1-based) or None if not in waitlist
        """
        if not self.connected:
            return None
        
        try:
            key = f"waitlist:session:{session_id}"
            student_key = f"waitlist:student:{session_id}:{student_email}"
            
            # Get rank in sorted set
            position = self.redis_client.zrank(key, student_key)
            if position is not None:
                return position + 1  # 1-based ranking
            return None
            
        except Exception as e:
            logger.error(f"Error getting waitlist position: {e}")
            return None
    
    def get_waitlist_for_session(self, session_id: int, limit: int = 50) -> List[Dict]:
        """
        Get waitlist for a session.
        
        Args:
            session_id: Session ID
            limit: Maximum number of entries to return
            
        Returns:
            List of waitlist entries
        """
        if not self.connected:
            return []
        
        try:
            key = f"waitlist:session:{session_id}"
            
            # Get student keys in order
            student_keys = self.redis_client.zrange(key, 0, limit - 1)
            
            waitlist = []
            for idx, student_key in enumerate(student_keys):
                student_data = self.redis_client.hgetall(student_key)
                if student_data:
                    student_data['position'] = idx + 1
                    waitlist.append(student_data)
            
            return waitlist
            
        except Exception as e:
            logger.error(f"Error getting waitlist: {e}")
            return []
    
    def remove_from_waitlist(self, session_id: int, student_email: str) -> bool:
        """
        Remove student from waitlist.
        
        Args:
            session_id: Session ID
            student_email: Student email
            
        Returns:
            True if removed successfully
        """
        if not self.connected:
            return False
        
        try:
            key = f"waitlist:session:{session_id}"
            student_key = f"waitlist:student:{session_id}:{student_email}"
            
            # Remove from sorted set
            self.redis_client.zrem(key, student_key)
            
            # Remove student data
            self.redis_client.delete(student_key)
            
            logger.info(f"Removed {student_email} from waitlist for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error removing from waitlist: {e}")
            return False
    
    def notify_next_in_line(self, session_id: int, db: Session) -> bool:
        """
        Notify next student in waitlist when a spot opens.
        
        Args:
            session_id: Session ID
            db: Database session
            
        Returns:
            True if notification sent
        """
        if not self.connected:
            return False
        
        try:
            # Get next student from waitlist
            key = f"waitlist:session:{session_id}"
            student_keys = self.redis_client.zrange(key, 0, 0)  # Get first
            
            if not student_keys:
                return False
            
            student_key = student_keys[0]
            student_data = self.redis_client.hgetall(student_key)
            
            if not student_data:
                return False
            
            # Update status to notified
            student_data['notified'] = True
            student_data['notified_at'] = datetime.now().isoformat()
            self.redis_client.hset(student_key, mapping=student_data)
            
            # Send notification (email/SMS)
            self._send_waitlist_notification(student_data, session_id)
            
            logger.info(f"Notified {student_data.get('student_email')} for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error notifying next in line: {e}")
            return False
    
    def _send_waitlist_notification(self, student_data: Dict, session_id: int):
        """
        Send waitlist notification to student.
        
        Args:
            student_data: Student information
            session_id: Session ID
        """
        # In production, integrate with email/SMS service
        email = student_data.get('student_email')
        logger.info(f"Would send waitlist notification to {email} for session {session_id}")
        
        # Placeholder for actual notification
        # email_service.send_waitlist_notification(student_data)
    
    def process_expired_waitlist(self, expiry_hours: int = 24):
        """
        Remove expired waitlist entries.
        
        Args:
            expiry_hours: Hours before waitlist entry expires
        """
        if not self.connected:
            return
        
        try:
            # Find all waitlist keys
            pattern = "waitlist:session:*"
            session_keys = self.redis_client.keys(pattern)
            
            for session_key in session_keys:
                # Get student keys
                student_keys = self.redis_client.zrange(session_key, 0, -1)
                
                for student_key in student_keys:
                    student_data = self.redis_client.hgetall(student_key)
                    
                    if student_data and 'added_at' in student_data:
                        added_at = datetime.fromisoformat(student_data['added_at'])
                        if datetime.now() - added_at > timedelta(hours=expiry_hours):
                            # Remove expired entry
                            self.redis_client.zrem(session_key, student_key)
                            self.redis_client.delete(student_key)
                            logger.info(f"Removed expired waitlist entry: {student_key}")
                            
        except Exception as e:
            logger.error(f"Error processing expired waitlist: {e}")
    
    def clear_waitlist(self, session_id: int) -> bool:
        """
        Clear entire waitlist for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            True if cleared successfully
        """
        if not self.connected:
            return False
        
        try:
            key = f"waitlist:session:{session_id}"
            
            # Get all student keys
            student_keys = self.redis_client.zrange(key, 0, -1)
            
            # Delete student data
            for student_key in student_keys:
                self.redis_client.delete(student_key)
            
            # Delete sorted set
            self.redis_client.delete(key)
            
            logger.info(f"Cleared waitlist for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing waitlist: {e}")
            return False

# Background queue processor
class QueueProcessor:
    """Background processor for queue operations."""
    
    def __init__(self, queue_service: QueueService, db: Session):
        self.queue_service = queue_service
        self.db = db
        self.running = False
    
    async def start(self):
        """Start the queue processor."""
        self.running = True
        logger.info("Queue processor started")
        
        while self.running:
            try:
                # Process expired waitlist entries
                self.queue_service.process_expired_waitlist()
                
                # Check for available spots and notify waitlist
                # This would query sessions with available spots
                # and notify next in line
                
                # Sleep for 5 minutes
                await asyncio.sleep(300)
                
            except Exception as e:
                logger.error(f"Queue processor error: {e}")
                await asyncio.sleep(60)  # Sleep on error
    
    def stop(self):
        """Stop the queue processor."""
        self.running = False
        logger.info("Queue processor stopped")

# Singleton instance
queue_service = QueueService()
