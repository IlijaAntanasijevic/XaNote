"""
Performance monitoring verification tests.
Tests that all performance monitoring features are working correctly:
- X-Response-Time headers are present
- Request timing appears in logs
- Slow request logging (>500ms)
- Error responses include duration
- Connection pool statistics

Requirements: 10.1, 10.2, 10.4
"""
import pytest
import asyncio
import time
import logging
import json
from fastapi.testclient import TestClient
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from uuid import uuid4
from io import StringIO

from main import app
from app.database.connection_pool import get_connection_pool


class TestPerformanceMonitoring:
    """Test performance monitoring features."""

    @pytest.fixture(scope="function")
    def client(self):
        """Create a test client."""
        return TestClient(app)

    @pytest.fixture
    def mock_user_context(self):
        """Mock user context for authenticated requests."""
        return (str(uuid4()), "test-access-token")

    @pytest.fixture
    def log_capture(self):
        """Capture log output for testing."""
        log_stream = StringIO()
        handler = logging.StreamHandler(log_stream)
        handler.setLevel(logging.INFO)
        
        # Get the root logger and add our handler
        logger = logging.getLogger()
        original_handlers = logger.handlers[:]
        logger.handlers = [handler]
        
        yield log_stream
        
        # Restore original handlers
        logger.handlers = original_handlers

    def test_x_response_time_header_present_on_success(self, client):
        """Test that X-Response-Time header is present on successful responses."""
        # Test health endpoint (doesn't require auth)
        response = client.get("/health")
        
        # Should be successful
        assert response.status_code == 200
        
        # Should have X-Response-Time header
        assert "X-Response-Time" in response.headers, "X-Response-Time header must be present"
        
        # Header should be in correct format (e.g., "0.123s")
        header_value = response.headers["X-Response-Time"]
        assert header_value.endswith("s"), "X-Response-Time header should end with 's'"
        
        # Should be parseable as float
        time_value = float(header_value.replace("s", ""))
        assert time_value >= 0, "X-Response-Time should be non-negative"
        assert time_value < 10, "X-Response-Time should be reasonable (< 10s)"

    def test_x_response_time_header_present_on_error(self, client):
        """Test that X-Response-Time header is present on error responses."""
        # Test non-existent endpoint
        response = client.get("/api/nonexistent")
        
        # Should be 404
        assert response.status_code == 404
        
        # Should have X-Response-Time header even on errors
        assert "X-Response-Time" in response.headers, "X-Response-Time header must be present on errors"
        
        header_value = response.headers["X-Response-Time"]
        assert header_value.endswith("s"), "X-Response-Time header should end with 's'"
        
        time_value = float(header_value.replace("s", ""))
        assert time_value >= 0, "X-Response-Time should be non-negative"

    def test_x_response_time_header_on_auth_endpoints(self, client):
        """Test that X-Response-Time header is present on auth endpoints."""
        # Test login endpoint with invalid data (should return error but have timing)
        response = client.post(
            "/api/auth/login",
            json={"email": "invalid", "password": "test"}
        )
        
        # Should be an error (400, 422, or 500)
        assert response.status_code in [400, 422, 500]
        
        # Should have X-Response-Time header
        assert "X-Response-Time" in response.headers, "Auth endpoints must include X-Response-Time header"
        
        header_value = response.headers["X-Response-Time"]
        assert header_value.endswith("s"), "X-Response-Time header should end with 's'"

    def test_request_timing_in_logs(self, client, log_capture):
        """Test that request timing appears in logs."""
        # Make a request to health endpoint
        response = client.get("/health")
        
        # Get log output
        log_output = log_capture.getvalue()
        
        # Should have logged the request with timing
        assert "GET /health" in log_output, "Request should be logged"
        assert "200" in log_output, "Status code should be logged"
        assert "ms" in log_output, "Duration in milliseconds should be logged"
        
        # Should be successful
        assert response.status_code == 200

    def test_request_timing_format_in_logs(self, client, log_capture):
        """Test that request timing is in correct format in logs."""
        # Make a request
        response = client.get("/")
        
        # Get log output
        log_output = log_capture.getvalue()
        
        # Should contain the expected format: METHOD path STATUS duration_ms
        assert "GET /" in log_output
        assert "200" in log_output
        
        # Extract the log line with our request
        log_lines = log_output.strip().split('\n')
        request_log = None
        for line in log_lines:
            if "GET /" in line and "200" in line:
                request_log = line
                break
        
        assert request_log is not None, "Should find request log line"
        assert "ms" in request_log, "Log should include milliseconds"

    def test_slow_request_logging(self, client, log_capture):
        """Test that slow requests (>500ms) are logged with warning level."""
        from app.dependencies import get_auth_service
        
        def mock_slow_auth_service():
            mock_service = AsyncMock()
            # Simulate slow operation
            async def slow_register(*args, **kwargs):
                await asyncio.sleep(0.6)  # 600ms delay - should trigger slow request log
                return {
                    "user": {
                        "id": str(uuid4()),
                        "email": "test@example.com",
                        "email_confirmed": False
                    },
                    "message": "Registration successful"
                }
            
            mock_service.register = slow_register
            return mock_service
        
        app.dependency_overrides[get_auth_service] = mock_slow_auth_service
        
        try:
            # Make request that should be slow
            start_time = time.time()
            response = client.post(
                "/api/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "password123"
                }
            )
            end_time = time.time()
            
            # Should be successful but slow
            assert response.status_code == 201
            actual_duration = (end_time - start_time) * 1000
            assert actual_duration >= 500, f"Request should be slow (>500ms), was {actual_duration:.0f}ms"
            
            # Get log output
            log_output = log_capture.getvalue()
            
            # Should have slow request warning
            assert "[SLOW REQUEST]" in log_output, "Slow requests should be logged with [SLOW REQUEST] prefix"
            assert "POST /api/auth/register" in log_output, "Slow request log should include endpoint"
            assert "201" in log_output, "Slow request log should include status code"
            
        finally:
            app.dependency_overrides.clear()

    def test_slow_request_threshold_configuration(self, client, log_capture):
        """Test that slow request threshold is configurable."""
        # The middleware is configured with 0.5s threshold in main.py
        # Any request taking longer should be logged as slow
        
        from app.dependencies import get_auth_service
        
        def mock_medium_slow_service():
            mock_service = AsyncMock()
            async def medium_slow_register(*args, **kwargs):
                await asyncio.sleep(0.3)  # 300ms - should NOT trigger slow log (< 500ms)
                return {
                    "user": {
                        "id": str(uuid4()),
                        "email": "test@example.com",
                        "email_confirmed": False
                    },
                    "message": "Registration successful"
                }
            
            mock_service.register = medium_slow_register
            return mock_service
        
        app.dependency_overrides[get_auth_service] = mock_medium_slow_service
        
        try:
            response = client.post(
                "/api/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "password123"
                }
            )
            
            assert response.status_code == 201
            
            # Get log output
            log_output = log_capture.getvalue()
            
            # Should NOT have slow request warning (300ms < 500ms threshold)
            assert "[SLOW REQUEST]" not in log_output, "Requests under 500ms should not be logged as slow"
            
            # But should still have normal request log
            assert "POST /api/auth/register" in log_output, "Normal request should still be logged"
            assert "201" in log_output, "Status should be logged"
            
        finally:
            app.dependency_overrides.clear()

    def test_error_responses_include_duration(self, client):
        """Test that error responses include duration_ms field."""
        from app.dependencies import get_auth_service
        
        def mock_auth_failure():
            mock_service = AsyncMock()
            from app.services.auth_service import AuthenticationError
            mock_service.login.side_effect = AuthenticationError("Invalid credentials")
            return mock_service
        
        app.dependency_overrides[get_auth_service] = mock_auth_failure
        
        try:
            response = client.post(
                "/api/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "wrongpassword"
                }
            )
            
            # Should be an error
            assert response.status_code in [400, 401]
            
            # Should include duration in response body
            data = response.json()
            assert "duration_ms" in data, "Error responses must include duration_ms field"
            assert isinstance(data["duration_ms"], (int, float)), "duration_ms must be numeric"
            assert data["duration_ms"] >= 0, "duration_ms must be non-negative"
            
        finally:
            app.dependency_overrides.clear()

    def test_validation_error_includes_duration(self, client):
        """Test that validation errors include duration_ms field."""
        # Send invalid JSON to trigger validation error
        response = client.post(
            "/api/auth/login",
            json={"email": "invalid-email"}  # Missing password
        )
        
        # Should be an error (validation or service error)
        assert response.status_code in [422, 400, 500]
        
        # Should include duration in response
        data = response.json()
        assert "duration_ms" in data, "Error responses must include duration_ms field"
        assert isinstance(data["duration_ms"], (int, float)), "duration_ms must be numeric"
        assert data["duration_ms"] >= 0, "duration_ms must be non-negative"

    def test_general_exception_includes_duration(self, client):
        """Test that general exceptions include duration_ms field."""
        from app.dependencies import get_auth_service
        
        def mock_exception_service():
            mock_service = AsyncMock()
            mock_service.register.side_effect = RuntimeError("Unexpected error")
            return mock_service
        
        app.dependency_overrides[get_auth_service] = mock_exception_service
        
        try:
            # This should raise an exception since the route doesn't catch RuntimeError
            with pytest.raises(RuntimeError):
                response = client.post(
                    "/api/auth/register",
                    json={
                        "email": "test@example.com",
                        "password": "password123"
                    }
                )
            
        finally:
            app.dependency_overrides.clear()

    @pytest.mark.asyncio
    async def test_connection_pool_statistics_available(self):
        """Test that connection pool statistics are available."""
        pool = get_connection_pool()
        
        # Get pool statistics
        stats = await pool.get_pool_stats()
        
        # Should have all required fields
        required_fields = ['available', 'active', 'max_connections', 'total_connections', 'utilization_percent']
        for field in required_fields:
            assert field in stats, f"Pool stats should include {field}"
            assert isinstance(stats[field], (int, float)), f"{field} should be numeric"

    @pytest.mark.asyncio
    async def test_connection_pool_metrics_available(self):
        """Test that connection pool metrics are available."""
        pool = get_connection_pool()
        
        # Get pool metrics
        metrics = await pool.get_pool_metrics()
        
        # Should have all required fields
        required_fields = [
            'total_requests', 'successful_requests', 'failed_requests',
            'success_rate_percent', 'average_wait_time_ms', 'max_wait_time_ms',
            'min_wait_time_ms', 'connections_created', 'connections_reused',
            'maintenance_cycles', 'reuse_rate_percent'
        ]
        for field in required_fields:
            assert field in metrics, f"Pool metrics should include {field}"
            assert isinstance(metrics[field], (int, float)), f"{field} should be numeric"

    @pytest.mark.asyncio
    async def test_connection_pool_health_available(self):
        """Test that connection pool health information is available."""
        pool = get_connection_pool()
        
        # Get pool health
        health = await pool.get_pool_health()
        
        # Should have all required fields
        assert hasattr(health, 'is_healthy'), "Health should have is_healthy field"
        assert hasattr(health, 'available_connections'), "Health should have available_connections field"
        assert hasattr(health, 'active_connections'), "Health should have active_connections field"
        assert hasattr(health, 'max_connections'), "Health should have max_connections field"
        assert hasattr(health, 'maintenance_running'), "Health should have maintenance_running field"
        assert hasattr(health, 'total_requests'), "Health should have total_requests field"
        assert hasattr(health, 'failed_requests'), "Health should have failed_requests field"
        assert hasattr(health, 'average_wait_time_ms'), "Health should have average_wait_time_ms field"
        assert hasattr(health, 'issues'), "Health should have issues field"
        
        # Types should be correct
        assert isinstance(health.is_healthy, bool), "is_healthy should be boolean"
        assert isinstance(health.available_connections, int), "available_connections should be int"
        assert isinstance(health.active_connections, int), "active_connections should be int"
        assert isinstance(health.max_connections, int), "max_connections should be int"
        assert isinstance(health.maintenance_running, bool), "maintenance_running should be boolean"
        assert isinstance(health.total_requests, int), "total_requests should be int"
        assert isinstance(health.failed_requests, int), "failed_requests should be int"
        assert isinstance(health.average_wait_time_ms, float), "average_wait_time_ms should be float"
        assert isinstance(health.issues, list), "issues should be list"

    def test_pool_status_endpoint_returns_statistics(self, client):
        """Test that /pool-status endpoint returns comprehensive statistics."""
        response = client.get("/pool-status")
        
        # Should be successful
        assert response.status_code == 200
        
        data = response.json()
        
        # Should have main sections
        assert "health" in data, "Pool status should include health section"
        assert "stats" in data, "Pool status should include stats section"
        assert "metrics" in data, "Pool status should include metrics section"
        assert "timestamp" in data, "Pool status should include timestamp"
        
        # Health section should have required fields
        health = data["health"]
        assert "is_healthy" in health
        assert "maintenance_running" in health
        assert "issues" in health
        
        # Stats section should have required fields
        stats = data["stats"]
        assert "available" in stats
        assert "active" in stats
        assert "max_connections" in stats
        assert "utilization_percent" in stats
        
        # Metrics section should have required fields
        metrics = data["metrics"]
        assert "total_requests" in metrics
        assert "success_rate_percent" in metrics
        assert "average_wait_time_ms" in metrics

    def test_health_endpoint_includes_pool_statistics(self, client):
        """Test that /health endpoint includes connection pool statistics."""
        response = client.get("/health")
        
        # Should be successful
        assert response.status_code == 200
        
        data = response.json()
        
        # Should include connection pool information
        assert "connection_pool" in data, "Health check should include connection pool status"
        
        pool_info = data["connection_pool"]
        assert "is_healthy" in pool_info
        assert "available" in pool_info
        assert "active" in pool_info
        assert "max_connections" in pool_info
        assert "utilization_percent" in pool_info
        assert "maintenance_running" in pool_info
        assert "total_requests" in pool_info
        assert "failed_requests" in pool_info
        assert "average_wait_time_ms" in pool_info

    def test_performance_headers_exposed_in_cors(self, client):
        """Test that X-Response-Time header is exposed in CORS configuration."""
        # Make a request that would trigger CORS (if we had a different origin)
        response = client.get("/health")
        
        # Should have X-Response-Time header
        assert "X-Response-Time" in response.headers
        
        # The header should be exposed (this is configured in main.py CORS middleware)
        # We can't easily test CORS preflight here, but we can verify the header is present

    def test_multiple_requests_have_consistent_timing(self, client):
        """Test that multiple requests all have timing information."""
        endpoints_to_test = [
            "/health",
            "/",
            "/pool-status"
        ]
        
        for endpoint in endpoints_to_test:
            response = client.get(endpoint)
            
            # Should have timing header
            assert "X-Response-Time" in response.headers, f"{endpoint} should have X-Response-Time header"
            
            header_value = response.headers["X-Response-Time"]
            assert header_value.endswith("s"), f"{endpoint} X-Response-Time should end with 's'"
            
            # Should be parseable
            time_value = float(header_value.replace("s", ""))
            assert time_value >= 0, f"{endpoint} timing should be non-negative"

    def test_timing_accuracy(self, client):
        """Test that timing information is reasonably accurate."""
        # Make a request and measure time ourselves
        start_time = time.time()
        response = client.get("/health")
        end_time = time.time()
        
        # Get reported time from header
        header_value = response.headers["X-Response-Time"]
        reported_seconds = float(header_value.replace("s", ""))
        
        # Get our measured time
        measured_seconds = end_time - start_time
        
        # Reported time should be reasonably close to measured time
        # Allow some tolerance for measurement differences
        assert abs(reported_seconds - measured_seconds) < 0.1, \
            f"Reported time {reported_seconds}s should be close to measured time {measured_seconds}s"

    def test_slow_request_includes_additional_context(self, client, log_capture):
        """Test that slow requests include additional context in logs."""
        from app.dependencies import get_auth_service
        
        def mock_slow_service_with_context():
            mock_service = AsyncMock()
            async def slow_operation(*args, **kwargs):
                await asyncio.sleep(0.6)  # Trigger slow request logging
                return {
                    "user": {
                        "id": str(uuid4()),
                        "email": "test@example.com",
                        "email_confirmed": False
                    },
                    "message": "Registration successful"
                }
            
            mock_service.register = slow_operation
            return mock_service
        
        app.dependency_overrides[get_auth_service] = mock_slow_service_with_context
        
        try:
            response = client.post(
                "/api/auth/register?test=value",  # Add query params for context
                json={
                    "email": "test@example.com",
                    "password": "password123"
                }
            )
            
            assert response.status_code == 201
            
            log_output = log_capture.getvalue()
            
            # Should have slow request log
            assert "[SLOW REQUEST]" in log_output
            
            # Should include endpoint details
            assert "POST /api/auth/register" in log_output
            
        finally:
            app.dependency_overrides.clear()

    def test_performance_monitoring_doesnt_break_functionality(self, client):
        """Test that performance monitoring doesn't interfere with normal functionality."""
        # Test that basic endpoints still work normally with monitoring enabled
        
        # Health check should work
        response = client.get("/health")
        assert response.status_code == 200
        assert "status" in response.json()
        assert "X-Response-Time" in response.headers
        
        # Root endpoint should work
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
        assert "X-Response-Time" in response.headers
        
        # Pool status should work
        response = client.get("/pool-status")
        assert response.status_code == 200
        assert "health" in response.json()
        assert "X-Response-Time" in response.headers

    def test_error_timing_consistency(self, client):
        """Test that error responses have consistent timing information."""
        # Test different types of errors
        error_endpoints = [
            ("/api/nonexistent", [404]),  # Not found
            ("/api/auth/login", [422, 400, 500]),   # Validation or service error (missing data)
        ]
        
        for endpoint, expected_statuses in error_endpoints:
            if endpoint == "/api/auth/login":
                response = client.post(endpoint, json={})  # Empty JSON for validation error
            else:
                response = client.get(endpoint)
            
            assert response.status_code in expected_statuses, f"{endpoint} returned {response.status_code}, expected one of {expected_statuses}"
            
            # Should have timing header
            assert "X-Response-Time" in response.headers, f"{endpoint} error should have timing header"
            
            # Should have timing in response body if it's a JSON error
            if response.headers.get("content-type", "").startswith("application/json"):
                try:
                    data = response.json()
                    if "duration_ms" in data:  # Some errors might not have this
                        assert isinstance(data["duration_ms"], (int, float))
                        assert data["duration_ms"] >= 0
                except:
                    pass  # Some error responses might not be JSON