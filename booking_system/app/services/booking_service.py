# app/services/booking_service.py
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from datetime import datetime, timedelta, date
from typing import List, Optional, Tuple, Dict


import logging


# Import models
from app.db.models import Session as SessionModel, Booking, BookingStatus, PaymentStatus

from app.schemas.booking import BookingCreate
from app.services.payment_service import PayFastService
from app.services.notification_service import NotificationService
from app.services.cache_service import cache_service  # Redis cache
from app.monitoring.performance import track_performance  # Performance tracking

logger = logging.getLogger(__name__)

class BookingService:
    def __init__(self, db: Session):
        self.db = db
        self.payment_service = PayFastService()
        self.notification_service = NotificationService()
    
    # ========== CACHE MANAGEMENT ==========
    
    def _generate_cache_key(self, filters: Optional[dict] = None) -> str:
        """Generate cache key from filters"""
        if not filters:
            return "sessions:all:available"
        
        key_parts = ["sessions"]
        for key, value in sorted(filters.items()):
            if value is not None:
                if isinstance(value, date):
                    value = value.isoformat()
                key_parts.append(f"{key}_{value}")
        
        return ":".join(key_parts)
    
    def _invalidate_session_caches(self, session_id: int = None):
        """Invalidate cache for sessions"""
        try:
            if session_id:
                # Invalidate specific session cache
                cache_service.invalidate_session_cache(session_id)
            # Always invalidate all sessions list cache
            cache_service.invalidate_all_sessions_cache()
        except Exception as e:
            logger.warning(f"Cache invalidation failed: {e}")
    
    # ========== SESSION MANAGEMENT ==========
    
    @track_performance("get_available_sessions", slow_threshold=0.5)
    def get_available_sessions(self, filters: Optional[dict] = None) -> List[SessionModel]:
        """Get available sessions with Redis caching"""
        
        # Generate cache key
        cache_key = self._generate_cache_key(filters)
        
        # Try cache first
        cached_sessions = cache_service.get_cached_sessions(cache_key)
        if cached_sessions:
            logger.info(f"✅ Cache hit: {cache_key}")
            return cached_sessions
        
        logger.info(f"🔍 Cache miss: {cache_key}")
        
        # Build query
        query = self.db.query(SessionModel).filter(
            SessionModel.is_active,
            SessionModel.is_bookable,
            SessionModel.start_time > datetime.now(),
            SessionModel.current_students < SessionModel.max_students
        )
        
        # Apply filters
        if filters:
            # Date filter
            if 'date' in filters and filters['date']:
                date_val = filters['date']
                if isinstance(date_val, str):
                    try:
                        date_val = datetime.strptime(date_val, '%Y-%m-%d').date()
                    except ValueError:
                        pass
                
                if isinstance(date_val, date):
                    start_of_day = datetime.combine(date_val, datetime.min.time())
                    end_of_day = start_of_day + timedelta(days=1)
                    query = query.filter(
                        SessionModel.start_time >= start_of_day,
                        SessionModel.start_time < end_of_day
                    )
            
            # Subject filter
            if 'subject' in filters and filters['subject']:
                query = query.filter(SessionModel.subject == filters['subject'])
            
            # Grade filter
            if 'grade' in filters and filters['grade']:
                query = query.filter(SessionModel.grade == str(filters['grade']))
            
            # Session type filter
            if 'session_type' in filters and filters['session_type']:
                query = query.filter(SessionModel.session_type == filters['session_type'])
        
        # Order by (optimized for user experience)
        query = query.order_by(
            SessionModel.start_time.asc(),
            SessionModel.session_type.asc(),
            SessionModel.subject.asc()
        )
        
        # Execute query
        sessions = query.all()
        
        # Add computed fields
        for session in sessions:
            session.spots_left = session.max_students - session.current_students
            session.is_available = session.spots_left > 0
            
            # Cache individual session availability
            availability_data = {
                'spots_left': session.spots_left,
                'is_available': session.is_available,
                'max_students': session.max_students,
                'current_students': session.current_students,
                'updated_at': datetime.now().isoformat()
            }
            cache_service.cache_session_availability(session.id, availability_data)
        
        # Cache the results (5 minutes for general, 1 minute for Sunday groups)
        ttl = 300  # 5 minutes default
        if filters and filters.get('session_type') == 'group':
            ttl = 60  # 1 minute for popular group sessions
        
        cache_service.cache_sessions(cache_key, sessions, ttl=ttl)
        
        return sessions
    
    @track_performance("get_session", slow_threshold=0.3)
    def get_session(self, session_id: int, use_cache: bool = True) -> Optional[SessionModel]:
        """Get a specific session with caching"""
        
        if use_cache:
            # Try to get availability from cache first
            cached = cache_service.get_cached_session_availability(session_id)
            if cached:
                # Get session from DB
                session = self.db.query(SessionModel).filter(
                    SessionModel.id == session_id
                ).first()
                
                if session:
                    # Apply cached availability data
                    session.spots_left = cached.get('spots_left', 0)
                    session.is_available = cached.get('is_available', False)
                    return session
        
        # Fallback to database
        session = self.db.query(SessionModel).filter(
            SessionModel.id == session_id
        ).first()
        
        if session:
            # Compute fields
            session.spots_left = session.max_students - session.current_students
            session.is_available = session.spots_left > 0 and session.is_active
            
            # Update cache
            availability_data = {
                'spots_left': session.spots_left,
                'is_available': session.is_available,
                'max_students': session.max_students,
                'current_students': session.current_students,
                'updated_at': datetime.now().isoformat()
            }
            cache_service.cache_session_availability(session.id, availability_data)
        
        return session
    
    # Add this function at the end of your booking_service.py file, before the class ends

@track_performance("update_booking_payment_status", slow_threshold=0.3)
def update_booking_payment_status(self, booking_id: int, payment_status: str, 
                                 payment_reference: str = None) -> Optional[Booking]:
    """
    Update payment status for a booking.
    This is the function that payments.py is trying to import.
    """
    booking = self.db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        return None
    
    # Map payment status string to PaymentStatus enum
    status_mapping = {
        'pending': PaymentStatus.PENDING,
        'complete': PaymentStatus.COMPLETE,
        'failed': PaymentStatus.FAILED,
        'cancelled': PaymentStatus.CANCELLED,
    }
    
    new_status = status_mapping.get(payment_status.lower())
    if new_status:
        booking.payment_status = new_status
        
        # If payment is complete, also update booking status
        if new_status == PaymentStatus.COMPLETE:
            booking.booking_status = BookingStatus.CONFIRMED
            booking.paid_at = datetime.now()
        
        if payment_reference:
            booking.payment_reference = payment_reference
        
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        
        # Invalidate caches
        self._invalidate_session_caches(booking.session_id)
        
        # Send notification if payment is complete
        if new_status == PaymentStatus.COMPLETE and self.notification_service:
            session = self.get_session(booking.session_id)
            if session:
                self.notification_service.send_booking_confirmation(
                    booking.student_email,
                    booking.student_name,
                    session,
                    booking
                )
    
    return booking
    
    @track_performance("get_popular_sessions", slow_threshold=0.4)
    def get_popular_sessions(self, limit: int = 10) -> List[SessionModel]:
        """Get most popular sessions (most booked) with caching"""
        
        # Try cache first
        cached = cache_service.get_cached_popular_sessions()
        if cached:
            return cached
        
        # Query popular sessions (most bookings, soonest dates)
        sessions = self.db.query(SessionModel).filter(
            SessionModel.is_active,
            SessionModel.is_bookable,
            SessionModel.start_time > datetime.now(),
            SessionModel.current_students < SessionModel.max_students
        ).order_by(
            SessionModel.current_students.desc(),  # Most booked first
            SessionModel.start_time.asc()          # Soonest dates first
        ).limit(limit).all()
        
        # Add computed fields
        for session in sessions:
            session.spots_left = session.max_students - session.current_students
            session.is_available = session.spots_left > 0
        
        # Cache for 10 minutes (popular sessions don't change often)
        cache_service.cache_popular_sessions(sessions, ttl=600)
        
        return sessions
    
    # ========== BOOKING MANAGEMENT ==========
    
    @track_performance("create_booking", slow_threshold=1.0)
    def create_booking(self, session_id: int, booking_data: BookingCreate) -> Tuple[bool, Optional[Booking], str]:
        """
        Thread-safe booking with Redis locking and cache invalidation.
        Returns: (success, booking, message)
        """
        user_id = booking_data.student_email
        
        # 1. Check rate limit for this user
        rate_key = f"ratelimit:user:{user_id}"
        allowed, remaining = cache_service.check_rate_limit(rate_key, 5, 60)
        if not allowed:
            return False, None, f"Too many booking attempts. Try again in {remaining} seconds."
        
        # 2. Acquire distributed lock to prevent race conditions
        # lock_key = f"booking:{session_id}:{user_id}"  # Unused variable removed
        if not cache_service.acquire_booking_lock(session_id, user_id, timeout=10):
            return False, None, "Another booking attempt is in progress. Please wait a moment."
        
        try:
            # 3. Get session with FOR UPDATE lock (database-level locking)
            session = self.db.query(SessionModel).filter(
                SessionModel.id == session_id,
                SessionModel.is_active,
                SessionModel.is_bookable,
                SessionModel.start_time > datetime.now()
            ).with_for_update().first()
            
            if not session:
                return False, None, "Session not found or not available for booking"
            
            # 4. Check capacity (re-check after lock)
            if session.current_students >= session.max_students:
                # Check if it's a group session for queue system
                if session.session_type == 'group' and session.max_students > 1:
                    # Add to queue instead
                    position = cache_service.add_to_booking_queue(session_id, {
                        'email': user_id,
                        'name': booking_data.student_name,
                        'phone': booking_data.student_phone,
                        'timestamp': datetime.now().isoformat()
                    })
                    logger.info(f"User added to queue: {user_id}, position {position}")
                    return False, None, f"Session is full. You are position {position} in the waitlist."
                else:
                    return False, None, "Session is fully booked"
            
            # 5. Check for duplicate booking
            existing_booking = self.db.query(Booking).filter(
                Booking.session_id == session_id,
                Booking.student_email == user_id,
                Booking.booking_status.in_([BookingStatus.PENDING, BookingStatus.PAID, BookingStatus.CONFIRMED])
            ).first()
            
            if existing_booking:
                return False, None, "You have already booked this session"
            
            # 6. Create booking
            booking = Booking(
                session_id=session_id,
                student_name=booking_data.student_name,
                student_email=user_id,
                student_phone=booking_data.student_phone,
                amount=session.price,
                currency="ZAR",
                booking_status=BookingStatus.PENDING,
                payment_status=PaymentStatus.PENDING,
                created_at=datetime.now()
            )
            
            self.db.add(booking)
            
            # 7. Update session student count
            session.current_students += 1
            self.db.add(session)
            
            # 8. Commit transaction
            self.db.commit()
            self.db.refresh(booking)
            
            # 9. Invalidate caches
            self._invalidate_session_caches(session_id)
            
            logger.info(f"✅ Booking created: {booking.id} for session {session_id}")
            
            # 10. Track successful booking in metrics
            if cache_service.is_available():
                cache_service._client.incr("metrics:bookings:success")
                cache_service._client.expire("metrics:bookings:success", 3600)
            
            return True, booking, "Booking created successfully"
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Booking failed: {e}", exc_info=True)
            
            # Track failed booking in metrics
            if cache_service.is_available():
                cache_service._client.incr("metrics:bookings:failed")
                cache_service._client.expire("metrics:bookings:failed", 3600)
            
            return False, None, f"Booking failed: {str(e)}"
        finally:
            # Always release the lock
            cache_service.release_booking_lock(session_id, user_id)
    
    @track_performance("bulk_book_session", slow_threshold=2.0)
    def bulk_book_session(self, session_id: int, booking_requests: List[BookingCreate]) -> List[Tuple[bool, str]]:
        """
        Handle multiple bookings for the same session (e.g., group bookings)
        with proper capacity management.
        """
        results = []
        
        # Get session first
        session = self.get_session(session_id, use_cache=False)
        if not session:
            return [(False, "Session not found") for _ in booking_requests]
        
        # Calculate available spots
        available_spots = session.max_students - session.current_students
        
        if len(booking_requests) > available_spots:
            # Handle partial booking
            for i, booking_data in enumerate(booking_requests):
                if i < available_spots:
                    success, booking, message = self.create_booking(session_id, booking_data)
                    results.append((success, message))
                else:
                    # Add to queue for remaining requests
                    position = cache_service.add_to_booking_queue(session_id, {
                        'email': booking_data.student_email,
                        'name': booking_data.student_name,
                        'phone': booking_data.student_phone,
                        'timestamp': datetime.now().isoformat()
                    })
                    logger.info(f"User added to queue in bulk: {booking_data.student_email}, position {position}")
                    results.append((False, f"Added to waitlist (position {position})"))
        else:
            # Try to book all
            for booking_data in booking_requests:
                success, booking, message = self.create_booking(session_id, booking_data)
                results.append((success, message))
        
        return results
    
    @track_performance("process_booking_queue", slow_threshold=0.5)
    def process_booking_queue(self, session_id: int) -> int:
        """
        Process waitlist queue when spots become available.
        Returns number of bookings processed.
        """
        session = self.get_session(session_id, use_cache=False)
        if not session:
            return 0
        
        available_spots = session.max_students - session.current_students
        
        if available_spots <= 0:
            return 0
        
        try:
            # Get next users from queue (implementation depends on your queue structure)
            # This is a simplified version - you'd need to implement the actual queue processing
            
            # Example: Get next N users from Redis sorted set
            if cache_service.is_available():
                queue_key = f"queue:session:{session_id}"
                
                # Get next N users (where N = available_spots)
                queue_members = cache_service._client.zrange(queue_key, 0, available_spots - 1, withscores=True)
                
                if queue_members:
                    logger.info(f"Processing queue for session {session_id}: {len(queue_members)} users in queue")
                    
                    # In a real implementation, you would:
                    # 1. Process each user in the queue
                    # 2. Attempt to book for them
                    # 3. Remove from queue if successful
                    # 4. Notify users via email
                    
                    # For now, just log and return count
                    processed_count = min(len(queue_members), available_spots)
                    logger.info(f"Would process {processed_count} users from queue for session {session_id}")
                    
                    # Track queue processing in metrics
                    cache_service._client.incrby("metrics:queue:processed", processed_count)
                    cache_service._client.expire("metrics:queue:processed", 3600)
                    
                    return processed_count
        
        except Exception as e:
            logger.error(f"Queue processing failed for session {session_id}: {e}")
        
        return 0
    
    # ========== PAYMENT AND CONFIRMATION ==========
    
    @track_performance("confirm_booking", slow_threshold=0.3)
    def confirm_booking(self, booking_id: int, payment_data: dict = None) -> Optional[Booking]:
        """Confirm a booking after payment"""
        booking = self.db.query(Booking).filter(Booking.id == booking_id).first()
        
        if not booking:
            return None
        
        # Update booking status
        booking.booking_status = BookingStatus.CONFIRMED
        booking.payment_status = PaymentStatus.COMPLETE
        booking.paid_at = datetime.now()
        
        if payment_data:
            booking.payment_reference = payment_data.get('payment_id', '')
            booking.merchant_order_id = payment_data.get('merchant_order_id', '')
        
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        
        # Invalidate caches
        self._invalidate_session_caches(booking.session_id)
        
        # Send confirmation
        session = self.get_session(booking.session_id)
        if session and self.notification_service:
            self.notification_service.send_booking_confirmation(
                booking.student_email,
                booking.student_name,
                session,
                booking
            )
        
        # Track confirmed booking in metrics
        if cache_service.is_available():
            cache_service._client.incr("metrics:bookings:confirmed")
            cache_service._client.expire("metrics:bookings:confirmed", 3600)
        
        return booking
    
    @track_performance("cancel_booking", slow_threshold=0.3)
    def cancel_booking(self, booking_id: int, user_email: str = None) -> bool:
        """Cancel a booking and free up the spot"""
        booking = self.db.query(Booking).filter(Booking.id == booking_id).first()
        
        if not booking:
            return False
        
        # Check authorization
        if user_email and booking.student_email != user_email:
            return False
        
        # Get session
        session = self.get_session(booking.session_id, use_cache=False)
        if not session:
            return False
        
        # Only allow cancellation if session hasn't started
        if session.start_time < datetime.now():
            return False
        
        # Update booking status
        booking.booking_status = BookingStatus.CANCELLED
        self.db.add(booking)
        
        # Free up the spot
        if session.current_students > 0:
            session.current_students -= 1
            self.db.add(session)
        
        self.db.commit()
        
        # Invalidate caches
        self._invalidate_session_caches(session.id)
        
        # Process waitlist if any
        if session.current_students < session.max_students:
            self.process_booking_queue(session.id)
        
        # Track cancelled booking in metrics
        if cache_service.is_available():
            cache_service._client.incr("metrics:bookings:cancelled")
            cache_service._client.expire("metrics:bookings:cancelled", 3600)
        
        return True
    
    # ========== STATISTICS AND MONITORING ==========
    
    @track_performance("get_booking_stats", slow_threshold=0.5)
    def get_booking_stats(self, days: int = 30) -> Dict:
        """Get booking statistics"""
        
        # Try cache first
        cache_key = f"stats:bookings:{days}"
        cached = cache_service.get_cached_sessions(cache_key)
        if cached:
            return cached
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        stats = {
            'total_bookings': 0,
            'confirmed_bookings': 0,
            'pending_bookings': 0,
            'cancelled_bookings': 0,
            'revenue': 0.0,
            'by_session_type': {},
            'by_subject': {},
            'daily_trend': [],
            'performance_metrics': {}
        }
        
        try:
            # Total bookings
            stats['total_bookings'] = self.db.query(Booking).filter(
                Booking.created_at >= start_date
            ).count()
            
            # Status breakdown
            for status in BookingStatus:
                count = self.db.query(Booking).filter(
                    Booking.created_at >= start_date,
                    Booking.booking_status == status
                ).count()
                stats[f"{status.value.lower()}_bookings"] = count
            
            # Revenue (only confirmed/paid bookings)
            revenue_result = self.db.query(func.sum(Booking.amount)).filter(
                Booking.created_at >= start_date,
                Booking.booking_status.in_([BookingStatus.CONFIRMED, BookingStatus.PAID]),
                Booking.payment_status == PaymentStatus.COMPLETE
            ).first()
            
            stats['revenue'] = float(revenue_result[0] or 0)
            
            # By session type
            session_types = self.db.query(
                SessionModel.session_type,
                func.count(Booking.id)
            ).join(Booking).filter(
                Booking.created_at >= start_date
            ).group_by(SessionModel.session_type).all()
            
            stats['by_session_type'] = {st: count for st, count in session_types}
            
            # Get performance metrics from Redis
            if cache_service.is_available():
                try:
                    stats['performance_metrics'] = {
                        'successful_bookings': int(cache_service._client.get("metrics:bookings:success") or 0),
                        'failed_bookings': int(cache_service._client.get("metrics:bookings:failed") or 0),
                        'confirmed_bookings': int(cache_service._client.get("metrics:bookings:confirmed") or 0),
                        'cancelled_bookings': int(cache_service._client.get("metrics:bookings:cancelled") or 0),
                        'queue_processed': int(cache_service._client.get("metrics:queue:processed") or 0),
                    }
                except Exception as e:
                    logger.warning(f"Failed to get Redis metrics: {e}")
            
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
        
        # Cache for 5 minutes
        cache_service.cache_sessions(cache_key, stats, ttl=300)
        
        return stats
    
    @track_performance("get_system_health", slow_threshold=0.2)
    def get_system_health(self) -> Dict:
        """Get system health status"""
        health = {
            'database': 'healthy',
            'redis': 'healthy',
            'sessions_available': 0,
            'upcoming_sessions': 0,
            'active_bookings': 0,
            'performance_metrics': {},
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            # Check database
            self.db.execute(text("SELECT 1"))
            
            # Check Redis
            if cache_service.is_available():
                health['redis'] = 'healthy'
                
                # Get Redis metrics
                try:
                    redis_info = cache_service._client.info()
                    health['performance_metrics']['redis'] = {
                        'memory_used': redis_info.get('used_memory_human', 'N/A'),
                        'connected_clients': redis_info.get('connected_clients', 0),
                        'ops_per_sec': redis_info.get('instantaneous_ops_per_sec', 0),
                    }
                except Exception as e:
                    logger.warning(f"Failed to get Redis info: {e}")
            else:
                health['redis'] = 'unavailable'
            
            # Get counts
            health['sessions_available'] = self.db.query(SessionModel).filter(
                SessionModel.is_active,
                SessionModel.is_bookable,
                SessionModel.start_time > datetime.now(),
                SessionModel.current_students < SessionModel.max_students
            ).count()
            
            health['upcoming_sessions'] = self.db.query(SessionModel).filter(
                SessionModel.start_time > datetime.now()
            ).count()
            
            health['active_bookings'] = self.db.query(Booking).filter(
                Booking.booking_status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED, BookingStatus.PAID])
            ).count()
            
            # Get cache statistics
            if cache_service.is_available():
                try:
                    health['performance_metrics']['cache'] = {
                        'session_caches': len(cache_service._client.keys("sessions:*")),
                        'active_locks': len(cache_service._client.keys("lock:*")),
                        'queue_entries': len(cache_service._client.keys("queue:*")),
                    }
                except Exception as e:
                    logger.warning(f"Failed to get cache stats: {e}")
            
        except Exception as e:
            health['database'] = 'unhealthy'
            health['error'] = str(e)
            logger.error(f"Health check failed: {e}")
        
        return health
    
    # ========== ADDITIONAL PERFORMANCE METHODS ==========
    
    @track_performance("get_session_analytics", slow_threshold=0.5)
    def get_session_analytics(self, session_id: int) -> Dict:
        """Get detailed analytics for a specific session"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        analytics = {
            'session_id': session_id,
            'subject': session.subject,
            'grade': session.grade,
            'session_type': session.session_type,
            'total_capacity': session.max_students,
            'current_bookings': session.current_students,
            'spots_left': session.spots_left,
            'fill_percentage': (session.current_students / session.max_students) * 100 if session.max_students > 0 else 0,
            'time_until_start': (session.start_time - datetime.now()).total_seconds() if session.start_time > datetime.now() else 0,
            'booking_history': [],
            'performance_metrics': {}
        }
        
        # Get booking history for this session
        bookings = self.db.query(Booking).filter(
            Booking.session_id == session_id
        ).order_by(Booking.created_at.desc()).limit(20).all()
        
        for booking in bookings:
            analytics['booking_history'].append({
                'booking_id': booking.id,
                'student_name': booking.student_name,
                'booking_status': booking.booking_status.value,
                'payment_status': booking.payment_status.value,
                'created_at': booking.created_at.isoformat() if booking.created_at else None,
                'paid_at': booking.paid_at.isoformat() if booking.paid_at else None
            })
        
        # Get cache hit rate for this session (if Redis is available)
        if cache_service.is_available():
            try:
                cache_hits_key = f"metrics:cache:hits:{session_id}"
                cache_misses_key = f"metrics:cache:misses:{session_id}"
                hits = int(cache_service._client.get(cache_hits_key) or 0)
                misses = int(cache_service._client.get(cache_misses_key) or 0)
                total = hits + misses
                if total > 0:
                    analytics['performance_metrics']['cache'] = {
                        'hits': hits,
                        'misses': misses,
                        'hit_rate': (hits / total) * 100
                    }
            except Exception as e:
                logger.warning(f"Failed to get cache analytics: {e}")
        
        return analytics
    
    @track_performance("cleanup_expired_data", slow_threshold=1.0)
    def cleanup_expired_data(self) -> Dict:
        """Clean up expired sessions, old cache entries, etc."""
        cleanup_stats = {
            'expired_sessions_deactivated': 0,
            'old_bookings_archived': 0,
            'cache_entries_cleaned': 0,
            'old_locks_cleared': 0,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            # Deactivate sessions that have passed
            expired_sessions = self.db.query(SessionModel).filter(
                SessionModel.start_time < datetime.now(),
                SessionModel.is_active
            ).update({"is_active": False})
            
            self.db.commit()
            cleanup_stats['expired_sessions_deactivated'] = expired_sessions
            
            # Archive old bookings (older than 90 days)
            ninety_days_ago = datetime.now() - timedelta(days=90)
            old_bookings = self.db.query(Booking).filter(
                Booking.created_at < ninety_days_ago,
                Booking.booking_status.in_([BookingStatus.CONFIRMED, BookingStatus.CANCELLED])
            ).count()
            
            # In a real system, you would move these to an archive table
            # For now, just track the count
            cleanup_stats['old_bookings_archived'] = old_bookings
            
            # Clean old cache entries (if Redis is available)
            if cache_service.is_available():
                try:
                    # Clean old locks (older than 1 hour)
                    lock_pattern = "lock:*"
                    locks = cache_service._client.keys(lock_pattern)
                    old_locks_cleared = 0
                    
                    for lock_key in locks:
                        ttl = cache_service._client.ttl(lock_key)
                        if ttl == -1:  # No expiration set
                            cache_service._client.delete(lock_key)
                            old_locks_cleared += 1
                    
                    cleanup_stats['old_locks_cleared'] = old_locks_cleared
                    
                    # Track cleanup in metrics
                    cache_service._client.incrby("metrics:cleanup:total", 
                        expired_sessions + old_bookings + old_locks_cleared)
                    cache_service._client.expire("metrics:cleanup:total", 86400)  # 24 hours
                    
                except Exception as e:
                    logger.warning(f"Failed to clean cache entries: {e}")
            
            logger.info(f"Cleanup completed: {cleanup_stats}")
            
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
            cleanup_stats['error'] = str(e)
        
        return cleanup_stats