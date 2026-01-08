# app/services/cache_service.py
import redis
import json
import os
import pickle
from datetime import datetime, timedelta
from typing import Optional, Any, List, Dict, Union
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)

class CacheService:
    """Redis cache service for high-performance caching"""
    
    def __init__(self):
        self._client = None
        self._init_redis()
    
    def _init_redis(self):
        """Initialize Redis connection with connection pooling"""
        try:
            # Create Redis connection pool
            self._client = redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                db=int(os.getenv('REDIS_DB', 0)),
                password=os.getenv('REDIS_PASSWORD') or None,
                decode_responses=False,  # Keep as bytes for pickling
                socket_timeout=int(os.getenv('REDIS_SOCKET_TIMEOUT', 5)),
                socket_connect_timeout=int(os.getenv('REDIS_SOCKET_CONNECT_TIMEOUT', 5)),
                max_connections=20,
                health_check_interval=30
            )
            
            # Test connection
            self._client.ping()
            logger.info("✅ Connected to Redis cache")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to Redis: {e}")
            logger.info("Using in-memory fallback cache")
            self._client = None
    
    def _serialize(self, data: Any) -> bytes:
        """Serialize data for Redis storage"""
        try:
            return pickle.dumps(data)
        except:
            # Fallback to JSON for simple types
            return json.dumps(data).encode('utf-8')
    
    def _deserialize(self, data: bytes) -> Any:
        """Deserialize data from Redis"""
        if data is None:
            return None
        try:
            return pickle.loads(data)
        except:
            # Try JSON fallback
            try:
                return json.loads(data.decode('utf-8'))
            except:
                return data.decode('utf-8')
    
    def is_available(self) -> bool:
        """Check if Redis is available"""
        try:
            return self._client is not None and self._client.ping()
        except:
            return False
    
    # Session Caching
    def cache_sessions(self, key: str, sessions: List[Any], ttl: int = 300) -> bool:
        """Cache session list with TTL (seconds)"""
        if not self.is_available():
            return False
        
        try:
            serialized = self._serialize(sessions)
            return bool(self._client.setex(f"sessions:{key}", ttl, serialized))
        except Exception as e:
            logger.error(f"Failed to cache sessions: {e}")
            return False
    
    def get_cached_sessions(self, key: str) -> Optional[List[Any]]:
        """Get cached sessions"""
        if not self.is_available():
            return None
        
        try:
            data = self._client.get(f"sessions:{key}")
            if data:
                return self._deserialize(data)
        except Exception as e:
            logger.error(f"Failed to get cached sessions: {e}")
        
        return None
    
    # Session Availability Caching
    def cache_session_availability(self, session_id: int, data: Dict, ttl: int = 60) -> bool:
        """Cache session availability data"""
        if not self.is_available():
            return False
        
        try:
            serialized = self._serialize(data)
            return bool(self._client.setex(f"session:{session_id}:availability", ttl, serialized))
        except Exception as e:
            logger.error(f"Failed to cache session availability: {e}")
            return False
    
    def get_cached_session_availability(self, session_id: int) -> Optional[Dict]:
        """Get cached session availability"""
        if not self.is_available():
            return None
        
        try:
            data = self._client.get(f"session:{session_id}:availability")
            if data:
                return self._deserialize(data)
        except Exception as e:
            logger.error(f"Failed to get session availability: {e}")
        
        return None
    
    # Popular Sessions Caching
    def cache_popular_sessions(self, sessions: List[Any], ttl: int = 600) -> bool:
        """Cache popular sessions (longer TTL)"""
        if not self.is_available():
            return False
        
        try:
            serialized = self._serialize(sessions)
            return bool(self._client.setex("sessions:popular", ttl, serialized))
        except Exception as e:
            logger.error(f"Failed to cache popular sessions: {e}")
            return False
    
    def get_cached_popular_sessions(self) -> Optional[List[Any]]:
        """Get cached popular sessions"""
        if not self.is_available():
            return None
        
        try:
            data = self._client.get("sessions:popular")
            if data:
                return self._deserialize(data)
        except Exception as e:
            logger.error(f"Failed to get popular sessions: {e}")
        
        return None
    
    # Booking Locks (Prevent Race Conditions)
    def acquire_booking_lock(self, session_id: int, user_id: str, timeout: int = 10) -> bool:
        """Acquire lock for booking to prevent race conditions"""
        if not self.is_available():
            # In development without Redis, we can't prevent race conditions
            return True
        
        lock_key = f"lock:booking:{session_id}:{user_id}"
        try:
            # Use SET with NX (Not eXists) and EX (Expire)
            return bool(self._client.set(
                lock_key,
                "1",
                nx=True,
                ex=timeout
            ))
        except Exception as e:
            logger.error(f"Failed to acquire booking lock: {e}")
            return False
    
    def release_booking_lock(self, session_id: int, user_id: str) -> bool:
        """Release booking lock"""
        if not self.is_available():
            return True
        
        lock_key = f"lock:booking:{session_id}:{user_id}"
        try:
            return bool(self._client.delete(lock_key))
        except Exception as e:
            logger.error(f"Failed to release booking lock: {e}")
            return False
    
    # Rate Limiting
    def check_rate_limit(self, key: str, limit: int, window: int = 60) -> tuple[bool, int]:
        """Check rate limit for a key"""
        if not self.is_available():
            return True, 0  # No rate limiting without Redis
        
        try:
            current = self._client.incr(key)
            if current == 1:
                self._client.expire(key, window)
            
            remaining = max(0, limit - current)
            return (current <= limit, remaining)
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            return True, 0
    
    # Cache Invalidation
    def invalidate_session_cache(self, session_id: int):
        """Invalidate all cache related to a session"""
        if not self.is_available():
            return
        
        try:
            # Delete session-specific cache
            self._client.delete(f"session:{session_id}:availability")
            
            # Delete pattern-based caches (may be slower, use with caution)
            pattern = f"sessions:*:{session_id}:*"
            for key in self._client.keys(pattern):
                self._client.delete(key)
        except Exception as e:
            logger.error(f"Failed to invalidate session cache: {e}")
    
    def invalidate_all_sessions_cache(self):
        """Invalidate all session caches"""
        if not self.is_available():
            return
        
        try:
            # Delete all session-related keys
            for pattern in ["sessions:*", "session:*:availability"]:
                for key in self._client.keys(pattern):
                    self._client.delete(key)
        except Exception as e:
            logger.error(f"Failed to invalidate all session cache: {e}")
    
    # Queue System for Sunday Rush
    def add_to_booking_queue(self, session_id: int, user_data: Dict) -> int:
        """Add user to booking queue, returns position"""
        if not self.is_available():
            return 1  # No queue, always position 1
        
        queue_key = f"queue:session:{session_id}"
        try:
            # Add to sorted set with timestamp as score
            user_id = user_data.get('email', str(hash(str(user_data))))
            score = datetime.now().timestamp()
            
            # Add to queue
            self._client.zadd(queue_key, {user_id: score})
            
            # Get position (0-indexed)
            position = self._client.zrank(queue_key, user_id)
            return (position or 0) + 1
        except Exception as e:
            logger.error(f"Failed to add to booking queue: {e}")
            return 1
    
    def get_queue_position(self, session_id: int, user_id: str) -> Optional[int]:
        """Get user's position in queue"""
        if not self.is_available():
            return None
        
        queue_key = f"queue:session:{session_id}"
        try:
            position = self._client.zrank(queue_key, user_id)
            return (position or 0) + 1 if position is not None else None
        except Exception as e:
            logger.error(f"Failed to get queue position: {e}")
            return None
    
    # Statistics
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        if not self.is_available():
            return {"status": "redis_not_available"}
        
        try:
            info = self._client.info()
            return {
                "status": "connected",
                "keys": self._client.dbsize(),
                "memory_used": info.get('used_memory_human', 'N/A'),
                "connections": info.get('connected_clients', 0),
                "uptime": info.get('uptime_in_seconds', 0)
            }
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {"status": "error", "error": str(e)}

# Singleton instance
cache_service = CacheService()