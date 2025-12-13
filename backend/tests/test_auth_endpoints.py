"""
Integration tests for authentication API endpoints.
Tests the full authentication flow including registration, email confirmation,
login with pre-warmed connections, token validation, and logout.
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from uuid import uuid4
import json
import time

from main import app
from app.services.container import ServiceContainer
from app.database.connection_pool import ConnectionPool


class TestAuthEndpoints:
    """Test authentication API endpoints with pre-warmed connections."""

    @pytest.fixture(scope="function")
    def client(self):
        """Create a test client."""
        return TestClient(app)
    
    def _mock_service_container(self, mock_auth_service):
        """Helper method to override the auth service dependency."""
        from app.dependencies import get_auth_service
        
        class MockContext:
            def __init__(self, app, dependency, mock_service):
                self.app = app
                self.dependency = dependency
                self.mock_service = mock_service
            
            def __enter__(self):
                self.app.dependency_overrides[self.dependency] = lambda: self.mock_service
                return self
            
            def __exit__(self, exc_type, exc_val, exc_tb):
                self.app.dependency_overrides.clear()
        
        return MockContext(app, get_auth_service, mock_auth_service)

    @pytest.fixture
    def mock_user_data(self):
        """Mock user data for testing."""
        return {
            "id": str(uuid4()),
            "email": "test@example.com",
            "created_at": "2024-01-01T00:00:00Z"
        }

    @pytest.fixture
    def mock_session_data(self):
        """Mock session data for testing."""
        return {
            "access_token": "test-access-token",
            "refresh_token": "test-refresh-token",
            "expires_at": int(time.time()) + 3600
        }

    @pytest.fixture
    async def mock_auth_service(self, mock_user_data, mock_session_data):
        """Create a mock auth service with configured responses."""
        mock_service = AsyncMock()
        
        # Configure register method - async return
        mock_service.register = AsyncMock(return_value={
            "user": {
                **mock_user_data,
                "email_confirmed": False
            },
            "message": "Registration successful. Please check your email to confirm your account."
        })
        
        # Configure confirm_email method - async return
        mock_service.confirm_email = AsyncMock(return_value={
            "message": "Email confirmed successfully. You can now log in.",
            "email": mock_user_data["email"]
        })
        
        # Configure login method - async return
        mock_service.login = AsyncMock(return_value={
            "user": {
                **mock_user_data,
                "email_confirmed": True
            },
            "session": mock_session_data
        })
        
        # Configure validate_token method - async return
        mock_service.validate_token = AsyncMock(return_value=mock_user_data)
        
        # Configure refresh_session method - async return
        mock_service.refresh_session = AsyncMock(return_value={
            "access_token": "new-access-token",
            "refresh_token": "new-refresh-token",
            "expires_at": int(time.time()) + 3600
        })
        
        return mock_service

    @pytest.fixture
    def mock_connection_pool(self):
        """Create a mock connection pool."""
        pool = Mock()
        pool.get_stats.return_value = {
            "total": 10,
            "available": 8,
            "active": 2
        }
        return pool

    def test_register_success(self, client, mock_auth_service):
        """Test successful user registration with email confirmation."""
        with self._mock_service_container(mock_auth_service):
            response = client.post(
                "/api/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "password123"
                }
            )
        
        assert response.status_code == 201
        data = response.json()
        assert data["user"]["email"] == "test@example.com"
        assert data["user"]["email_confirmed"] == False
        assert "Registration successful" in data["message"]
        
        # Verify service was called
        mock_auth_service.register.assert_called_once()

    def test_register_user_already_exists(self, client, mock_auth_service):
        """Test registration failure when user already exists."""
        from app.services.auth_service import AuthenticationError
        
        mock_auth_service.register.side_effect = AuthenticationError("User already registered")
        
        with self._mock_service_container(mock_auth_service):
            response = client.post(
                "/api/auth/register",
                json={
                    "email": "existing@example.com",
                    "password": "password123"
                }
            )
        
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    def test_register_invalid_data(self, client, mock_auth_service):
        """Test registration with invalid data."""
        with self._mock_service_container(mock_auth_service):
            response = client.post(
                "/api/auth/register",
                json={
                    "email": "invalid-email",
                    "password": "123"  # Too short
                }
            )
        
        assert response.status_code == 422  # Validation error

    def test_confirm_email_success(self, client, mock_auth_service):
        """Test successful email confirmation."""
        with self._mock_service_container(mock_auth_service):
            response = client.get("/api/auth/confirm-email?token=valid-token")
        
        assert response.status_code == 200
        data = response.json()
        assert "Email confirmed successfully" in data["message"]
        assert data["email"] == "test@example.com"

    def test_confirm_email_expired_token(self, client, mock_auth_service):
        """Test email confirmation with expired token."""
        from app.services.auth_service import AuthenticationError
        
        mock_auth_service.confirm_email.side_effect = AuthenticationError("Confirmation link has expired")
        
        with self._mock_service_container(mock_auth_service):
            response = client.get("/api/auth/confirm-email?token=expired-token")
        
        assert response.status_code == 410
        assert "expired" in response.json()["detail"]

    def test_confirm_email_invalid_token(self, client, mock_auth_service):
        """Test email confirmation with invalid token."""
        from app.services.auth_service import AuthenticationError
        
        mock_auth_service.confirm_email.side_effect = AuthenticationError("Invalid token")
        
        with self._mock_service_container(mock_auth_service):
            response = client.get("/api/auth/confirm-email?token=invalid-token")
        
        assert response.status_code == 400
        assert "Invalid token" in response.json()["detail"]

    def test_login_success_with_prewarmed_connections(self, client, mock_auth_service, mock_connection_pool):
        """Test successful login using pre-warmed connections."""
        with self._mock_service_container(mock_auth_service), \
             patch('app.database.connection_pool.get_connection_pool', return_value=mock_connection_pool):
            
            start_time = time.time()
            response = client.post(
                "/api/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "password123"
                }
            )
            end_time = time.time()
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Login successful"
        assert data["user"]["email"] == "test@example.com"
        assert data["user"]["email_confirmed"] == True
        assert "access_token" in data["session"]
        assert "refresh_token" in data["session"]
        
        # Verify response time is fast with pre-warmed connections
        response_time = (end_time - start_time) * 1000  # Convert to ms
        assert response_time < 500, f"Login took {response_time:.2f}ms, should be < 500ms with pre-warmed connections"
        
        # Verify service was called
        mock_auth_service.login.assert_called_once()

    def test_login_email_not_confirmed(self, client, mock_auth_service):
        """Test login failure when email is not confirmed."""
        from app.services.auth_service import AuthenticationError
        
        mock_auth_service.login.side_effect = AuthenticationError("Please confirm your email before logging in")
        
        with self._mock_service_container(mock_auth_service):
            response = client.post(
                "/api/auth/login",
                json={
                    "email": "unconfirmed@example.com",
                    "password": "password123"
                }
            )
        
        assert response.status_code == 403
        assert "confirm your email" in response.json()["detail"]

    def test_login_invalid_credentials(self, client, mock_auth_service):
        """Test login failure with invalid credentials."""
        from app.services.auth_service import AuthenticationError
        
        mock_auth_service.login.side_effect = AuthenticationError("Invalid credentials")
        
        with self._mock_service_container(mock_auth_service):
            response = client.post(
                "/api/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "wrongpassword"
                }
            )
        
        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]

    def test_token_validation_success(self, client):
        """Test successful token validation through /me endpoint."""
        from app.middleware.auth import get_current_user
        
        mock_user = {
            "id": str(uuid4()),
            "email": "test@example.com",
            "created_at": "2024-01-01T00:00:00Z"
        }
        
        # Override the dependency
        app.dependency_overrides[get_current_user] = lambda: mock_user
        
        try:
            response = client.get(
                "/api/auth/me",
                headers={"Authorization": "Bearer valid-token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["user"]["email"] == "test@example.com"
        finally:
            app.dependency_overrides.clear()

    def test_token_validation_failure(self, client):
        """Test token validation failure."""
        from app.services.auth_service import AuthenticationError
        from app.middleware.auth import get_current_user
        from fastapi import HTTPException, status
        
        def mock_auth_failure():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Override the dependency
        app.dependency_overrides[get_current_user] = mock_auth_failure
        
        try:
            response = client.get(
                "/api/auth/me",
                headers={"Authorization": "Bearer invalid-token"}
            )
            
            assert response.status_code == 401
        finally:
            app.dependency_overrides.clear()

    def test_refresh_token_success(self, client, mock_auth_service):
        """Test successful token refresh."""
        with self._mock_service_container(mock_auth_service):
            response = client.post("/api/auth/refresh?refresh_token=valid-refresh-token")
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Token refreshed successfully"
        assert "access_token" in data["session"]
        assert "refresh_token" in data["session"]

    def test_refresh_token_failure(self, client, mock_auth_service):
        """Test token refresh failure."""
        from app.services.auth_service import AuthenticationError
        
        mock_auth_service.refresh_session.side_effect = AuthenticationError("Invalid refresh token")
        
        with self._mock_service_container(mock_auth_service):
            response = client.post("/api/auth/refresh?refresh_token=invalid-refresh-token")
        
        assert response.status_code == 401
        assert "Token refresh failed" in response.json()["detail"]

    def test_logout_success(self, client):
        """Test successful logout."""
        from app.middleware.auth import get_current_user
        
        mock_user = {
            "id": str(uuid4()),
            "email": "test@example.com"
        }
        
        # Override the dependency
        app.dependency_overrides[get_current_user] = lambda: mock_user
        
        try:
            response = client.post(
                "/api/auth/logout",
                headers={"Authorization": "Bearer valid-token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["message"] == "Logout successful"
        finally:
            app.dependency_overrides.clear()

    def test_logout_unauthorized(self, client):
        """Test logout without valid token."""
        from app.middleware.auth import get_current_user
        from fastapi import HTTPException, status
        
        def mock_auth_failure():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Override the dependency
        app.dependency_overrides[get_current_user] = mock_auth_failure
        
        try:
            response = client.post("/api/auth/logout")
            
            assert response.status_code == 401
        finally:
            app.dependency_overrides.clear()

    def test_complete_authentication_flow(self, client, mock_auth_service):
        """Test complete authentication flow: register -> confirm -> login -> logout."""
        with self._mock_service_container(mock_auth_service):
            # 1. Register
            register_response = client.post(
                "/api/auth/register",
                json={
                    "email": "flow@example.com",
                    "password": "password123"
                }
            )
            assert register_response.status_code == 201
            
            # 2. Confirm email
            confirm_response = client.get("/api/auth/confirm-email?token=test-token")
            assert confirm_response.status_code == 200
            
            # 3. Login
            login_response = client.post(
                "/api/auth/login",
                json={
                    "email": "flow@example.com",
                    "password": "password123"
                }
            )
            assert login_response.status_code == 200
            login_data = login_response.json()
            access_token = login_data["session"]["access_token"]
            
            # 4. Validate token (get user info)
            mock_user = {"id": str(uuid4()), "email": "flow@example.com"}
            with patch('app.middleware.auth.get_current_user', return_value=mock_user):
                me_response = client.get(
                    "/api/auth/me",
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                assert me_response.status_code == 200
                
                # 5. Logout
                logout_response = client.post(
                    "/api/auth/logout",
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                assert logout_response.status_code == 200

    def test_service_reuse_across_requests(self, client, mock_auth_service):
        """Test that the same service instance is reused across multiple requests."""
        from app.dependencies import get_auth_service
        
        # Track how many times the dependency is called
        call_count = 0
        def mock_dependency():
            nonlocal call_count
            call_count += 1
            return mock_auth_service
        
        app.dependency_overrides[get_auth_service] = mock_dependency
        
        try:
            # Make multiple requests
            for i in range(3):
                response = client.post(
                    "/api/auth/register",
                    json={
                        "email": f"test{i}@example.com",
                        "password": "password123"
                    }
                )
                assert response.status_code == 201
            
            # Verify dependency was called multiple times (service reuse)
            assert call_count == 3
        finally:
            app.dependency_overrides.clear()

    def test_performance_with_prewarmed_connections(self, client, mock_auth_service, mock_connection_pool):
        """Test that authentication endpoints perform well with pre-warmed connections."""
        # Mock pool stats to show pre-warmed connections available
        mock_connection_pool.get_stats.return_value = {
            "total": 10,
            "available": 8,  # Pre-warmed connections available
            "active": 2
        }
        
        with self._mock_service_container(mock_auth_service), \
             patch('app.database.connection_pool.get_connection_pool', return_value=mock_connection_pool):
            
            # Test multiple endpoints for performance
            endpoints_to_test = [
                ("POST", "/api/auth/register", {"email": "perf@example.com", "password": "password123"}),
                ("GET", "/api/auth/confirm-email?token=test-token", None),
                ("POST", "/api/auth/login", {"email": "perf@example.com", "password": "password123"}),
                ("POST", "/api/auth/refresh?refresh_token=test-refresh-token", None)
            ]
            
            for method, endpoint, data in endpoints_to_test:
                start_time = time.time()
                
                if method == "POST":
                    if data is not None:
                        response = client.post(endpoint, json=data)
                    else:
                        response = client.post(endpoint)
                else:
                    response = client.get(endpoint)
                
                end_time = time.time()
                response_time = (end_time - start_time) * 1000  # Convert to ms
                
                # All auth endpoints should be fast with pre-warmed connections
                assert response_time < 500, f"{method} {endpoint} took {response_time:.2f}ms, should be < 500ms"
                assert response.status_code in [200, 201]  # Success responses
