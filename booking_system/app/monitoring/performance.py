# app/monitoring/performance.py
import time
import logging
from functools import wraps
from typing import Callable, Any
from datetime import datetime, timedelta
from app.services.cache_service import cache_service

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """Performance tracking and monitoring utility"""
    
    @staticmethod
    def track(metric_name: str, slow_threshold: float = 1.0):
        """
        Decorator to track function performance with Redis metrics
        
        Args:
            metric_name: Name of the metric to track
            slow_threshold: Threshold in seconds to log as slow operation
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                start_time = time.perf_counter()
                try:
                    result = await func(*args, **kwargs)
                    elapsed = time.perf_counter() - start_time
                    PerformanceTracker._record_metric(metric_name, elapsed, success=True)
                    
                    if elapsed > slow_threshold:
                        logger.warning(
                            f"SLOW OPERATION: {metric_name} took {elapsed:.3f}s "
                            f"(args={args}, kwargs={kwargs})"
                        )
                    
                    return result
                except Exception as e:
                    elapsed = time.perf_counter() - start_time
                    PerformanceTracker._record_metric(metric_name, elapsed, success=False)
                    logger.error(
                        f"ERROR in {metric_name}: {e} (took {elapsed:.3f}s)",
                        exc_info=True
                    )
                    raise
            
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                start_time = time.perf_counter()
                try:
                    result = func(*args, **kwargs)
                    elapsed = time.perf_counter() - start_time
                    PerformanceTracker._record_metric(metric_name, elapsed, success=True)
                    
                    if elapsed > slow_threshold:
                        logger.warning(
                            f"SLOW OPERATION: {metric_name} took {elapsed:.3f}s "
                            f"(args={args}, kwargs={kwargs})"
                        )
                    
                    return result
                except Exception as e:
                    elapsed = time.perf_counter() - start_time
                    PerformanceTracker._record_metric(metric_name, elapsed, success=False)
                    logger.error(
                        f"ERROR in {metric_name}: {e} (took {elapsed:.3f}s)",
                        exc_info=True
                    )
                    raise
            
            # Return appropriate wrapper
            if hasattr(func, '__await__') or hasattr(func, '__anext__'):
                return async_wrapper
            return sync_wrapper
        
        return decorator
    
    @staticmethod
    def _record_metric(metric_name: str, elapsed: float, success: bool):
        """Record metric in Redis"""
        try:
            if cache_service.is_available():
                # Record response time in sorted set
                timestamp = int(time.time() * 1000)  # Milliseconds
                cache_key = f"metrics:{metric_name}:response_times"
                
                # Store with timestamp as score for time-series data
                cache_service._client.zadd(cache_key, {str(elapsed): timestamp})
                
                # Keep only last hour of data (cleanup old entries)
                one_hour_ago = timestamp - (3600 * 1000)
                cache_service._client.zremrangebyscore(cache_key, 0, one_hour_ago)
                
                # Limit set size
                cache_service._client.zremrangebyrank(cache_key, 0, -1000)  # Keep last 1000
                
                # Record success/failure count
                status_key = f"metrics:{metric_name}:{ 'success' if success else 'error' }"
                cache_service._client.incr(status_key)
                cache_service._client.expire(status_key, 3600)  # Expire after 1 hour
                
                # Record percentile data
                percentile_key = f"metrics:{metric_name}:percentiles"
                cache_service._client.hincrby(percentile_key, "count", 1)
                cache_service._client.hincrbyfloat(percentile_key, "total_time", elapsed)
                cache_service._client.expire(percentile_key, 3600)
                
        except Exception as e:
            logger.warning(f"Failed to record metric {metric_name}: {e}")
    
    @classmethod
    def get_metrics(cls, metric_name: str = None, time_window: int = 3600) -> dict:
        """Get performance metrics from Redis"""
        try:
            if not cache_service.is_available():
                return {"error": "Redis not available"}
            
            metrics = {}
            
            if metric_name:
                # Get specific metric
                response_times_key = f"metrics:{metric_name}:response_times"
                success_key = f"metrics:{metric_name}:success"
                error_key = f"metrics:{metric_name}:error"
                percentile_key = f"metrics:{metric_name}:percentiles"
                
                # Get response times
                times = cache_service._client.zrange(
                    response_times_key, 0, -1, withscores=True
                )
                if times:
                    values = [float(t[0]) for t in times]
                    metrics.update({
                        "count": len(values),
                        "avg": sum(values) / len(values),
                        "min": min(values),
                        "max": max(values),
                        "p95": sorted(values)[int(len(values) * 0.95)] if len(values) > 1 else 0,
                        "p99": sorted(values)[int(len(values) * 0.99)] if len(values) > 1 else 0,
                    })
                
                # Get success/error counts
                success_count = cache_service._client.get(success_key)
                error_count = cache_service._client.get(error_key)
                
                if success_count:
                    metrics["success_count"] = int(success_count)
                if error_count:
                    metrics["error_count"] = int(error_count)
                
                # Get percentile data
                percentile_data = cache_service._client.hgetall(percentile_key)
                if percentile_data:
                    metrics["total_requests"] = int(percentile_data.get(b"count", 0))
                    metrics["total_time"] = float(percentile_data.get(b"total_time", 0))
                
            else:
                # Get all metrics
                pattern = "metrics:*:response_times"
                metric_keys = cache_service._client.keys(pattern)
                
                for key in metric_keys:
                    key_str = key.decode()
                    name = key_str.split(":")[1]  # Extract metric name
                    metrics[name] = cls.get_metrics(name, time_window)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get metrics: {e}")
            return {"error": str(e)}
    
    @classmethod
    def get_system_metrics(cls) -> dict:
        """Get comprehensive system metrics"""
        try:
            if not cache_service.is_available():
                return {"redis": "unavailable"}
            
            # Get Redis info
            redis_info = cache_service._client.info()
            
            # Get key patterns
            session_keys = len(cache_service._client.keys("sessions:*"))
            lock_keys = len(cache_service._client.keys("lock:*"))
            queue_keys = len(cache_service._client.keys("queue:*"))
            metric_keys = len(cache_service._client.keys("metrics:*"))
            
            return {
                "redis": {
                    "memory_used": redis_info.get("used_memory_human", "N/A"),
                    "connected_clients": redis_info.get("connected_clients", 0),
                    "total_keys": redis_info.get("db0", {}).get("keys", 0),
                    "ops_per_sec": redis_info.get("instantaneous_ops_per_sec", 0),
                    "uptime": redis_info.get("uptime_in_seconds", 0),
                },
                "cache": {
                    "session_keys": session_keys,
                    "lock_keys": lock_keys,
                    "queue_keys": queue_keys,
                    "metric_keys": metric_keys,
                },
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get system metrics: {e}")
            return {"error": str(e)}
    
    @classmethod
    def clear_metrics(cls, metric_name: str = None):
        """Clear performance metrics"""
        try:
            if not cache_service.is_available():
                return False
            
            if metric_name:
                # Clear specific metric
                patterns = [
                    f"metrics:{metric_name}:response_times",
                    f"metrics:{metric_name}:success",
                    f"metrics:{metric_name}:error",
                    f"metrics:{metric_name}:percentiles",
                ]
            else:
                # Clear all metrics
                patterns = ["metrics:*"]
            
            for pattern in patterns:
                keys = cache_service._client.keys(pattern)
                if keys:
                    cache_service._client.delete(*keys)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear metrics: {e}")
            return False

# Create global instance
performance_tracker = PerformanceTracker()

# Convenience decorator
track_performance = performance_tracker.track