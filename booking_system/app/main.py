# app/main.py
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.middleware.gzip import GZipMiddleware
import uvicorn
import time
import logging
from contextlib import asynccontextmanager
from datetime import datetime
import os
from dotenv import load_dotenv

from app.db.database import engine, Base, get_db
from app.api.endpoints import sessions, bookings, payments
from app.services.cache_service import cache_service
from app.monitoring.performance import performance_tracker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events for startup and shutdown
    Handles database initialization and cleanup
    """
    # Startup
    logger.info("🚀 Starting Tutoring Booking System...")
    logger.info(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create database tables (if they don't exist)
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created/verified")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    # Check Redis connection
    if cache_service.is_available():
        logger.info("✅ Redis cache connected")
    else:
        logger.warning("⚠️ Redis cache not available - using fallback")
    
    # Log configuration
    logger.info(f"🌐 Server: {os.getenv('HOST', '0.0.0.0')}:{os.getenv('PORT', '8000')}")
    logger.info(f"🗄️  Database: {os.getenv('DATABASE_URL', 'Not configured')[:50]}...")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down Tutoring Booking System...")
    
    # Clear old metrics on shutdown
    try:
        performance_tracker.clear_metrics()
        logger.info("✅ Performance metrics cleared")
    except Exception as e:
        logger.warning(f"⚠️ Failed to clear metrics: {e}")

# Create FastAPI app with lifespan
app = FastAPI(
    title="Tutoring Booking System API",
    description="High-performance booking system for Mathematics and Physical Sciences tutoring sessions with Redis caching and monitoring",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# ========== MIDDLEWARE ==========

# CORS Middleware
cors_origins_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000")
cors_origins = [origin.strip() for origin in cors_origins_str.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["X-RateLimit-Remaining", "X-Response-Time"]
)

# GZip Compression Middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Request Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests with performance timing"""
    start_time = time.perf_counter()
    
    # Generate request ID
    request_id = f"{int(time.time())}-{hash(request.client.host if request.client else 'unknown') % 10000}"
    
    # Add request ID to state
    request.state.request_id = request_id
    
    # Log request start
    logger.info(
        f"📥 REQUEST [{request_id}] {request.method} {request.url.path} "
        f"from {request.client.host if request.client else 'unknown'}"
    )
    
    try:
        response = await call_next(request)
        process_time = time.perf_counter() - start_time
        
        # Add headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = f"{process_time:.3f}"
        
        # Log completion
        log_level = logging.WARNING if process_time > 1.0 else logging.INFO
        logger.log(
            log_level,
            f"📤 RESPONSE [{request_id}] {request.method} {request.url.path} "
            f"status={response.status_code} time={process_time:.3f}s"
        )
        
        # Track slow requests
        if process_time > 1.0:
            logger.warning(
                f"🐌 SLOW REQUEST [{request_id}] {request.method} {request.url.path} "
                f"took {process_time:.3f}s"
            )
            # Record in Redis metrics
            performance_tracker._record_metric(
                "slow_requests",
                process_time,
                success=response.status_code < 400
            )
        
        return response
        
    except Exception as e:
        process_time = time.perf_counter() - start_time
        logger.error(
            f"💥 ERROR [{request_id}] {request.method} {request.url.path} "
            f"error={str(e)} time={process_time:.3f}s",
            exc_info=True
        )
        raise

# Rate Limiting Middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Global rate limiting with Redis"""
    
    # Skip rate limiting for health checks and docs
    skip_paths = ["/health", "/metrics", "/docs", "/redoc", "/openapi.json", "/favicon.ico"]
    if any(request.url.path.startswith(path) for path in skip_paths):
        return await call_next(request)
    
    client_ip = request.client.host if request.client else "unknown"
    
    # Global IP-based rate limiting
    global_key = f"ratelimit:global:{client_ip}"
    allowed_global, remaining_global = cache_service.check_rate_limit(global_key, 100, 60)
    
    # Endpoint-specific rate limiting
    endpoint_key = f"ratelimit:endpoint:{request.url.path}:{client_ip}"
    
    # Different limits for different endpoints
    if request.url.path.startswith("/api/v1/bookings"):
        allowed_endpoint, remaining_endpoint = cache_service.check_rate_limit(endpoint_key, 10, 60)
    elif request.url.path.startswith("/api/v1/sessions"):
        allowed_endpoint, remaining_endpoint = cache_service.check_rate_limit(endpoint_key, 30, 60)
    else:
        allowed_endpoint, remaining_endpoint = cache_service.check_rate_limit(endpoint_key, 50, 60)
    
    if not allowed_global or not allowed_endpoint:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later.",
            headers={
                "Retry-After": "60",
                "X-RateLimit-Global-Remaining": "0",
                "X-RateLimit-Endpoint-Remaining": "0"
            }
        )
    
    response = await call_next(request)
    
    # Add rate limit headers
    response.headers.update({
        "X-RateLimit-Global-Remaining": str(remaining_global),
        "X-RateLimit-Endpoint-Remaining": str(remaining_endpoint),
        "X-RateLimit-Global-Limit": "100",
        "X-RateLimit-Endpoint-Limit": "10" if request.url.path.startswith("/api/v1/bookings") else "30"
    })
    
    return response

# Database Session Middleware (for per-request DB sessions)
@app.middleware("http")
async def db_session_middleware(request: Request, call_next):
    """Attach database session to request state"""
    from app.db.database import SessionLocal
    
    db = SessionLocal()
    request.state.db = db
    
    try:
        response = await call_next(request)
    finally:
        db.close()
    
    return response

# ========== INCLUDE ROUTERS ==========

app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(bookings.router, prefix="/api/v1/bookings", tags=["bookings"])
app.include_router(payments.router, prefix="/api/v1/payments", tags=["payments"])

# ========== HEALTH & MONITORING ENDPOINTS ==========

@app.get("/")
async def root():
    """Root endpoint with system information"""
    return {
        "message": "Tutoring Booking System API",
        "version": "2.0.0",
        "status": "operational",
        "features": [
            "Redis caching & session management",
            "Rate limiting & request throttling",
            "Performance monitoring & metrics",
            "Queue system for high-demand sessions",
            "Thread-safe booking with distributed locks",
            "Comprehensive API documentation"
        ],
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "api_docs": "/docs",
            "api_schema": "/openapi.json",
            "health_check": "/health",
            "system_metrics": "/metrics",
            "cache_stats": "/cache/stats",
            "sessions_api": "/api/v1/sessions",
            "bookings_api": "/api/v1/bookings",
            "payments_api": "/api/v1/payments"
        }
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    health_status = {
        "status": "healthy",
        "service": "tutoring-booking-system",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "components": {}
    }
    
    # Check Redis
    try:
        redis_ok = cache_service.is_available()
        health_status["components"]["redis"] = {
            "status": "healthy" if redis_ok else "unhealthy",
            "message": "Connected" if redis_ok else "Not connected"
        }
    except Exception as e:
        health_status["components"]["redis"] = {
            "status": "error",
            "message": str(e)
        }
    
    # Check Database
    try:
        from sqlalchemy import text
        db = next(get_db())
        db.execute(text("SELECT 1"))
        db.close()
        health_status["components"]["database"] = {
            "status": "healthy",
            "message": "Connected"
        }
    except Exception as e:
        health_status["components"]["database"] = {
            "status": "error",
            "message": str(e)
        }
        health_status["status"] = "degraded"
    
    # Check cache service
    try:
        cache_stats = cache_service.get_cache_stats()
        health_status["components"]["cache_service"] = {
            "status": "healthy",
            "stats": cache_stats
        }
    except Exception as e:
        health_status["components"]["cache_service"] = {
            "status": "error",
            "message": str(e)
        }
    
    # Add uptime
    if hasattr(app.state, 'startup_time'):
        uptime = datetime.now() - app.state.startup_time
        health_status["uptime_seconds"] = uptime.total_seconds()
    
    return health_status

@app.get("/metrics")
async def get_metrics():
    """Get performance metrics (Prometheus-style)"""
    try:
        # Get system metrics
        system_metrics = performance_tracker.get_system_metrics()
        
        # Get endpoint metrics
        endpoint_metrics = performance_tracker.get_metrics()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "system": system_metrics,
            "endpoints": endpoint_metrics,
            "cache": cache_service.get_cache_stats() if cache_service.is_available() else {}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {e}")

@app.get("/metrics/{metric_name}")
async def get_metric_detail(metric_name: str, hours: int = 1):
    """Get detailed metrics for a specific endpoint"""
    try:
        metrics = performance_tracker.get_metrics(metric_name, hours * 3600)
        return {
            "metric": metric_name,
            "time_window_hours": hours,
            "data": metrics,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metric: {e}")

@app.get("/cache/stats")
async def get_cache_stats():
    """Get Redis cache statistics"""
    try:
        if not cache_service.is_available():
            return {"status": "redis_not_available"}
        
        stats = cache_service.get_cache_stats()
        
        # Add key patterns
        patterns = {
            "sessions:*": len(cache_service._client.keys("sessions:*")),
            "lock:*": len(cache_service._client.keys("lock:*")),
            "queue:*": len(cache_service._client.keys("queue:*")),
            "ratelimit:*": len(cache_service._client.keys("ratelimit:*")),
            "metrics:*": len(cache_service._client.keys("metrics:*")),
        }
        
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "redis": stats,
            "key_patterns": patterns,
            "total_keys": sum(patterns.values())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get cache stats: {e}")

@app.delete("/cache/clear")
async def clear_cache(pattern: str = "*"):
    """Clear cache (admin only - use with caution)"""
    try:
        if not cache_service.is_available():
            return {"status": "redis_not_available"}
        
        keys = cache_service._client.keys(pattern)
        if keys:
            deleted = cache_service._client.delete(*keys)
            return {
                "status": "success",
                "message": f"Cleared {deleted} keys matching pattern '{pattern}'",
                "keys_deleted": deleted
            }
        else:
            return {
                "status": "success",
                "message": f"No keys found matching pattern '{pattern}'",
                "keys_deleted": 0
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {e}")

@app.get("/api/v1")
async def api_v1_root():
    """API v1 root endpoint"""
    return {
        "api": "v1",
        "name": "Tutoring Booking System API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "documentation": "/docs",
        "endpoints": {
            "sessions": {
                "available": "/api/v1/sessions/available",
                "popular": "/api/v1/sessions/popular",
                "get_session": "/api/v1/sessions/{id}"
            },
            "bookings": {
                "create": "/api/v1/bookings/",
                "bulk_create": "/api/v1/bookings/bulk/{session_id}",
                "get": "/api/v1/bookings/{id}",
                "queue_position": "/api/v1/bookings/queue/{session_id}/position",
                "stats": "/api/v1/bookings/stats"
            },
            "payments": {
                "initiate": "/api/v1/payments/initiate",
                "callback": "/api/v1/payments/callback"
            }
        }
    }

# ========== ERROR HANDLERS ==========

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "path": request.url.path,
            "method": request.method,
            "timestamp": datetime.now().isoformat(),
            "request_id": getattr(request.state, 'request_id', 'unknown')
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "path": request.url.path,
            "method": request.method,
            "timestamp": datetime.now().isoformat(),
            "request_id": getattr(request.state, 'request_id', 'unknown')
        }
    )

# ========== APPLICATION STARTUP ==========

if __name__ == "__main__":
    # Store startup time
    app.state.startup_time = datetime.now()
    
    # Run the application
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        reload=os.getenv("ENVIRONMENT", "development") == "development",
        workers=int(os.getenv("WORKERS", "2")),
        log_level="info",
        access_log=True
    )