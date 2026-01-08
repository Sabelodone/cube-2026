# app/middleware/rate_limiter.py
from fastapi import HTTPException, Request
from starlette.middleware.base import BaseHTTPMiddleware
import redis
import time
from app.services.cache_service import cache_service

class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
    
    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host
        
        # Skip rate limiting for certain paths
        if request.url.path.startswith("/health") or request.url.path.startswith("/docs"):
            return await call_next(request)
        
        # Rate limit per IP
        key = f"rate_limit:{client_ip}"
        
        # Get current count
        current = cache_service.redis_client.get(key)
        current = int(current) if current else 0
        
        if current >= self.requests_per_minute:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again later."
            )
        
        # Increment count
        cache_service.redis_client.incr(key)
        
        # Set expiry if this is the first request
        if current == 0:
            cache_service.redis_client.expire(key, 60)  # Reset after 60 seconds
        
        # Add rate limit headers
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(self.requests_per_minute - current - 1)
        
        return response

# Also add endpoint-specific rate limiting
def booking_rate_limit(key: str, limit: int = 5, window: int = 60):
    """Decorator for specific endpoint rate limiting"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            request = kwargs.get('request')
            if request:
                user_email = getattr(request.state, 'user_email', request.client.host)
                cache_key = f"rate_limit:{key}:{user_email}"
                
                current = cache_service.redis_client.get(cache_key)
                current = int(current) if current else 0
                
                if current >= limit:
                    raise HTTPException(
                        status_code=429,
                        detail=f"Too many booking attempts. Please wait {window} seconds."
                    )
                
                cache_service.redis_client.incr(cache_key)
                if current == 0:
                    cache_service.redis_client.expire(cache_key, window)
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator