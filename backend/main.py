from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv
import time
import logging
import sys
from datetime import datetime

from app.routes import auth_router, exercises_router, templates_router, sessions_router, progress_router
from app.config import get_settings
from app.database import get_supabase_client
from app.middleware.performance import PerformanceMiddleware
from app.database.connection_pool import initialize_connection_pool, get_connection_pool
from app.services.container import initialize_service_container, shutdown_service_container, get_service_container

load_dotenv()

settings = get_settings()

# Configure logging based on environment
def configure_logging():
    """Configure logging to console in development, file in production."""
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_level = logging.INFO
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # Remove existing handlers
    logger.handlers = []
    
    if settings.is_production:
        # Production: log to file
        file_handler = logging.FileHandler("app.log")
        file_handler.setFormatter(logging.Formatter(log_format))
        logger.addHandler(file_handler)
    else:
        # Development: log to console
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(logging.Formatter(log_format))
        logger.addHandler(console_handler)

configure_logging()

# Create module-level logger after configuring logging
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Gym Tracker API",
    version=settings.api_version,
    description="Fast, minimalist workout logging and tracking API",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
)


@app.on_event("startup")
async def startup_event():
    """
    Initialize services and pre-warm connections during application startup.
    
    This startup handler:
    1. Pre-warms the connection pool with 3 connections
    2. Initializes the service container with pooled clients
    3. Starts background maintenance tasks
    
    This eliminates the overhead of creating services and clients during
    request processing, significantly improving response times.
    
    Requirements: 12.1, 12.2, 13.2
    """
    logger.info("Starting application initialization")
    
    try:
        # Step 1: Initialize and pre-warm the connection pool
        logger.info("Initializing connection pool")
        await initialize_connection_pool(min_connections=3)
        
        # Step 2: Initialize service container with pooled clients
        logger.info("Initializing service container")
        container = await initialize_service_container()
        
        # Log initialization success
        pool_stats = await get_connection_pool().get_pool_stats()
        container_stats = container.get_service_stats()
        
        logger.info(
            f"Application startup complete - "
            f"Pool: {pool_stats['available']} available, {pool_stats['active']} active | "
            f"Services: {container_stats['service_count']} initialized"
        )
        
    except Exception as e:
        logger.error(f"Failed to initialize application: {e}")
        # Re-raise to prevent app from starting with broken initialization
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """
    Clean up resources during application shutdown.
    
    This shutdown handler:
    1. Shuts down the service container
    2. Returns all pooled clients to the connection pool
    3. Closes all connections and stops background tasks
    
    Requirements: 12.1, 12.2
    """
    logger.info("Starting application shutdown")
    
    try:
        # Step 1: Shutdown service container (returns clients to pool)
        logger.info("Shutting down service container")
        await shutdown_service_container()
        
        # Step 2: Close connection pool and stop maintenance tasks
        logger.info("Shutting down connection pool")
        pool = get_connection_pool()
        await pool.close_all()
        
        logger.info("Application shutdown complete")
        
    except Exception as e:
        logger.error(f"Error during application shutdown: {e}")
        # Don't re-raise during shutdown


# Custom exception handlers to include timing information
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Handle HTTPException and include request timing in response.
    """
    # Get request start time from state if available
    duration_ms = None
    if hasattr(request.state, "start_time"):
        duration = time.time() - request.state.start_time
        duration_ms = round(duration * 1000, 2)
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "duration_ms": duration_ms,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle validation errors and include request timing in response.
    """
    # Get request start time from state if available
    duration_ms = None
    if hasattr(request.state, "start_time"):
        duration = time.time() - request.state.start_time
        duration_ms = round(duration * 1000, 2)
    
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors(),
            "duration_ms": duration_ms,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle unexpected exceptions and include request timing in response.
    """
    # Get request start time from state if available
    duration_ms = None
    if hasattr(request.state, "start_time"):
        duration = time.time() - request.state.start_time
        duration_ms = round(duration * 1000, 2)
    
    # Log the error
    logging.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "duration_ms": duration_ms,
        },
    )


# Performance monitoring middleware (add first to track total request time)
app.add_middleware(PerformanceMiddleware, slow_request_threshold=0.5)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*", "X-Response-Time"],  # Expose performance header
)

# Include routers
app.include_router(auth_router)
app.include_router(exercises_router)
app.include_router(templates_router)
app.include_router(sessions_router)
app.include_router(progress_router)


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.
    Returns service status, database connectivity, and service container status.
    """
    start_time = time.time()
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.environment,
        "version": settings.api_version,
    }
    
    # Check service container status
    try:
        container = get_service_container()
        if container.is_initialized():
            health_status["service_container"] = "initialized"
            container_stats = container.get_service_stats()
            health_status["services_count"] = container_stats['service_count']
        else:
            health_status["service_container"] = "not_initialized"
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["service_container"] = "error"
        health_status["container_error"] = str(e)
        health_status["status"] = "unhealthy"
    
    # Check connection pool status with enhanced health monitoring
    try:
        pool = get_connection_pool()
        pool_health = await pool.get_pool_health()
        
        health_status["connection_pool"] = {
            "is_healthy": pool_health.is_healthy,
            "available": pool_health.available_connections,
            "active": pool_health.active_connections,
            "max_connections": pool_health.max_connections,
            "utilization_percent": round(
                pool_health.active_connections / pool_health.max_connections * 100, 2
            ) if pool_health.max_connections > 0 else 0,
            "maintenance_running": pool_health.maintenance_running,
            "total_requests": pool_health.total_requests,
            "failed_requests": pool_health.failed_requests,
            "average_wait_time_ms": pool_health.average_wait_time_ms,
            "issues": pool_health.issues
        }
        
        # Mark overall health as unhealthy if pool has issues
        if not pool_health.is_healthy:
            health_status["status"] = "unhealthy"
            
    except Exception as e:
        health_status["connection_pool"] = "error"
        health_status["pool_error"] = str(e)
        health_status["status"] = "unhealthy"
    
    # Check database connectivity using pooled client
    try:
        pool = get_connection_pool()
        client = await pool.get_client()
        try:
            # Simple query to verify database connection
            client.table("exercises").select("id").limit(1).execute()
            health_status["database"] = "connected"
        finally:
            await pool.return_client(client)
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["database"] = "disconnected"
        health_status["error"] = str(e)
        return JSONResponse(
            status_code=503,
            content=health_status
        )
    
    # Add response time
    health_status["response_time_ms"] = round((time.time() - start_time) * 1000, 2)
    
    return health_status


@app.get("/pool-status")
async def pool_status():
    """
    Detailed connection pool status endpoint for monitoring and debugging.
    Returns comprehensive pool metrics, health status, and performance data.
    """
    try:
        pool = get_connection_pool()
        
        # Get all pool information
        health = await pool.get_pool_health()
        stats = await pool.get_pool_stats()
        metrics = await pool.get_pool_metrics()
        
        return {
            "health": {
                "is_healthy": health.is_healthy,
                "maintenance_running": health.maintenance_running,
                "last_maintenance_check": health.last_maintenance_check,
                "issues": health.issues
            },
            "stats": stats,
            "metrics": metrics,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting pool status: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to get pool status",
                "detail": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Gym Tracker API",
        "version": settings.api_version,
        "docs": "/docs" if not settings.is_production else "disabled in production",
    }
