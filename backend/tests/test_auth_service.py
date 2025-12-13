"""
Tests for authentication service.
"""
import pytest
from unittest.mock import Mock, AsyncMock, MagicMock
from uuid import uuid4

from app.services.auth_service import AuthService, AuthenticationError
from app.models.schemas import UserCreate, UserLogin


class TestAuthService:
    """Test authentication service."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock Supabase client."""
        client = Mock()
        client.auth = Mock()
        return client

    @pytest.fixture
    def auth_service(self, mock_client, monkeypatch):
        """Create an AuthService instance with mock client."""
        # Mock the admin client
        mock_admin_client = Mock()
        mock_admin_client.table.return_value.insert.return_value.execute.return_value = Mock()
        
        # Mock the email service
        mock_email_service = Mock()
        mock_email_service.send_confirmation_email.return_value = True
        mock_email_service.generate_confirmation_token.return_value = "test-token"
        
        # Patch the dependencies
        monkeypatch.setattr("app.services.auth_service.get_supabase_admin_client", lambda: mock_admin_client)
        
        # Create a mock EmailService class with static method
        class MockEmailService:
            @staticmethod
            def generate_confirmation_token():
                return "test-token"
            
            def send_confirmation_email(self, *args, **kwargs):
                return True
        
        monkeypatch.setattr("app.services.auth_service.EmailService", MockEmailService)
        
        service = AuthService(client=mock_client)
        service.admin_client = mock_admin_client
        service.email_service = mock_email_service
        return service

    async def test_register_success(self, auth_service, mock_client):
        """Test successful user registration."""
        # Setup mock response
        mock_user = Mock()
        mock_user.id = str(uuid4())
        mock_user.email = "test@example.com"
        mock_user.created_at = "2024-01-01T00:00:00Z"
        
        mock_session = Mock()
        mock_session.access_token = "test-access-token"
        mock_session.refresh_token = "test-refresh-token"
        mock_session.expires_at = 1234567890
        
        mock_response = Mock()
        mock_response.user = mock_user
        mock_response.session = mock_session
        
        mock_client.auth.sign_up.return_value = mock_response
        
        # Test registration
        user_data = UserCreate(email="test@example.com", password="password123")
        result = await auth_service.register(user_data)
        
        # Verify
        assert result["user"]["id"] == mock_user.id
        assert result["user"]["email"] == "test@example.com"
        assert result["user"]["email_confirmed"] == False
        assert "message" in result
        mock_client.auth.sign_up.assert_called_once()

    async def test_register_failure_no_user(self, auth_service, mock_client):
        """Test registration failure when no user is returned."""
        mock_response = Mock()
        mock_response.user = None
        mock_client.auth.sign_up.return_value = mock_response
        
        user_data = UserCreate(email="test@example.com", password="password123")
        
        with pytest.raises(AuthenticationError):
            await auth_service.register(user_data)

    async def test_login_success(self, auth_service, mock_client):
        """Test successful user login."""
        # Setup mock response
        mock_user = Mock()
        mock_user.id = str(uuid4())
        mock_user.email = "test@example.com"
        mock_user.created_at = "2024-01-01T00:00:00Z"
        
        mock_session = Mock()
        mock_session.access_token = "test-access-token"
        mock_session.refresh_token = "test-refresh-token"
        mock_session.expires_at = 1234567890
        
        mock_response = Mock()
        mock_response.user = mock_user
        mock_response.session = mock_session
        
        mock_client.auth.sign_in_with_password.return_value = mock_response
        
        # Mock email confirmation check to return True
        auth_service.is_email_confirmed = AsyncMock(return_value=True)
        
        # Test login
        credentials = UserLogin(email="test@example.com", password="password123")
        result = await auth_service.login(credentials)
        
        # Verify
        assert result["user"]["id"] == mock_user.id
        assert result["user"]["email"] == "test@example.com"
        assert result["session"]["access_token"] == "test-access-token"
        mock_client.auth.sign_in_with_password.assert_called_once()

    async def test_login_failure_invalid_credentials(self, auth_service, mock_client):
        """Test login failure with invalid credentials."""
        mock_response = Mock()
        mock_response.user = None
        mock_response.session = None
        mock_client.auth.sign_in_with_password.return_value = mock_response
        
        credentials = UserLogin(email="test@example.com", password="wrongpassword")
        
        with pytest.raises(AuthenticationError):
            await auth_service.login(credentials)

    async def test_validate_token_success(self, auth_service, mock_client):
        """Test successful token validation."""
        mock_user = Mock()
        mock_user.id = "test-user-id"
        mock_user.email = "test@example.com"
        mock_user.created_at = "2024-01-01T00:00:00Z"
        
        mock_response = Mock()
        mock_response.user = mock_user
        
        mock_client.auth.get_user.return_value = mock_response
        
        result = await auth_service.validate_token("test-token")
        
        assert result["id"] == "test-user-id"
        assert result["email"] == "test@example.com"
        mock_client.auth.get_user.assert_called_once_with("test-token")

    async def test_validate_token_failure(self, auth_service, mock_client):
        """Test token validation failure."""
        mock_response = Mock()
        mock_response.user = None
        mock_client.auth.get_user.return_value = mock_response
        
        with pytest.raises(AuthenticationError):
            await auth_service.validate_token("invalid-token")

    async def test_logout(self, auth_service, mock_client):
        """Test user logout."""
        # Logout should not raise an exception
        await auth_service.logout("test-token")
        
        # Verify sign_out was called
        mock_client.auth.sign_out.assert_called_once()

    async def test_refresh_session_success(self, auth_service, mock_client):
        """Test successful session refresh."""
        mock_session = Mock()
        mock_session.access_token = "new-access-token"
        mock_session.refresh_token = "new-refresh-token"
        mock_session.expires_at = 1234567890
        
        mock_response = Mock()
        mock_response.session = mock_session
        
        mock_client.auth.refresh_session.return_value = mock_response
        
        result = await auth_service.refresh_session("old-refresh-token")
        
        assert result["access_token"] == "new-access-token"
        assert result["refresh_token"] == "new-refresh-token"
        mock_client.auth.refresh_session.assert_called_once_with("old-refresh-token")

    async def test_refresh_session_failure(self, auth_service, mock_client):
        """Test session refresh failure."""
        mock_response = Mock()
        mock_response.session = None
        mock_client.auth.refresh_session.return_value = mock_response
        
        with pytest.raises(AuthenticationError):
            await auth_service.refresh_session("invalid-refresh-token")
