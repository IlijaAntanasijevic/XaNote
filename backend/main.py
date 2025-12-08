from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import time
from datetime import datetime

from app.routes import auth_router, exercises_router, templates_router, sessions_router, progress_router
from app.config import get_settings
from app.database import get_supabase_client

load_dotenv()

settings = get_settings()

app = FastAPI(
    title="Gym Tracker API",
    version=settings.api_version,
    description="Fast, minimalist workout logging and tracking API",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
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
    Returns service status and database connectivity.
    """
    start_time = time.time()
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.environment,
        "version": settings.api_version,
    }
    
    # Check database connectivity
    try:
        supabase = get_supabase_client()
        # Simple query to verify database connection
        supabase.table("exercises").select("id").limit(1).execute()
        health_status["database"] = "connected"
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


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Gym Tracker API",
        "version": settings.api_version,
        "docs": "/docs" if not settings.is_production else "disabled in production",
    }
