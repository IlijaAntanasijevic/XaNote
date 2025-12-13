"""
Performance monitoring middleware for FastAPI.
Logs request duration and adds timing headers to responses.
"""
import time
import logging
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class PerformanceMiddleware(BaseHTTPMiddleware):
    """
    Middleware to track and log request performance.
    
    Features:
    - Logs request duration for all requests
    - Adds X-Response-Time header to all responses
    - Logs slow requests (>500ms) with additional details
    """
    
    def __init__(self, app, slow_request_threshold: float = 0.5):
        """
        Initialize performance middleware.
        
        Args:
            app: FastAPI application instance
            slow_request_threshold: Threshold in seconds for slow request logging (default: 0.5s)
        """
        super().__init__(app)
        self.slow_request_threshold = slow_request_threshold
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and add performance tracking.
        
        Args:
            request: Incoming HTTP request
            call_next: Next middleware or route handler
            
        Returns:
            Response with added performance headers
        """
        # Record start time and store in request state for exception handlers
        start_time = time.time()
        request.state.start_time = start_time
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        duration_ms = duration * 1000
        
        # Add timing header to response
        response.headers["X-Response-Time"] = f"{duration:.3f}s"
        
        # Log request with timing
        log_message = (
            f"{request.method} {request.url.path} "
            f"{response.status_code} {duration_ms:.0f}ms"
        )
        
        # Log slow requests with warning level
        if duration > self.slow_request_threshold:
            logger.warning(f"[SLOW REQUEST] {log_message}")
            
            # Add additional context for slow requests
            if hasattr(request.state, "user_id"):
                logger.warning(f"  User ID: {request.state.user_id}")
            
            # Log query parameters if present
            if request.query_params:
                logger.warning(f"  Query params: {dict(request.query_params)}")
        else:
            # Log normal requests at info level
            logger.info(log_message)
        
        return response
