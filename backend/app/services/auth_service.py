"""
Authentication service for user registration, login, and token validation.
"""
from typing import Dict, Optional
from uuid import UUID
from datetime import datetime, timedelta
from supabase import Client

from app.database import get_supabase_client, get_supabase_admin_client
from app.models.schemas import UserCreate, UserLogin
from app.services.email_service import EmailService


class AuthenticationError(Exception):
    """Custom authentication error."""
    pass


class AuthService:
    """Service for handling authentication operations."""
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize AuthService.
        
        Args:
            client: Optional Supabase client. If not provided, creates a new one.
        """
        self.client = client or get_supabase_client()
        self.admin_client = get_supabase_admin_client()
        self.email_service = EmailService()
    
    async def register(self, user_data: UserCreate, base_url: str = "http://localhost:5173") -> Dict:
        """
        Register a new user and send confirmation email.
        
        Args:
            user_data: User registration data (email and password)
            base_url: Base URL for confirmation link
            
        Returns:
            Dict containing user data (without session - requires email confirmation)
            
        Raises:
            AuthenticationError: If registration fails
        """
        try:
            # Create user with Supabase (auto-confirm disabled in Supabase settings)
            response = self.client.auth.sign_up({
                "email": user_data.email,
                "password": user_data.password,
                "options": {
                    "email_redirect_to": f"{base_url}/login"
                }
            })
            
            if not response.user:
                raise AuthenticationError("Registration failed: No user returned")
            
            # Generate confirmation token
            confirmation_token = EmailService.generate_confirmation_token()
            expires_at = datetime.utcnow() + timedelta(hours=24)
            
            # Store confirmation token in database using admin client to bypass RLS
            self.admin_client.table("email_confirmations").insert({
                "user_id": response.user.id,
                "email": user_data.email,
                "token": confirmation_token,
                "expires_at": expires_at.isoformat(),
                "confirmed": False
            }).execute()
            
            # Send confirmation email
            email_sent = self.email_service.send_confirmation_email(
                to_email=user_data.email,
                confirmation_token=confirmation_token,
                base_url=base_url
            )
            
            if not email_sent:
                raise AuthenticationError("Failed to send confirmation email")
            
            return {
                "user": {
                    "id": response.user.id,
                    "email": response.user.email,
                    "created_at": response.user.created_at,
                    "email_confirmed": False
                },
                "message": "Registration successful. Please check your email to confirm your account."
            }
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise AuthenticationError(f"Registration failed: {str(e)}")
    
    async def confirm_email(self, token: str) -> Dict:
        """
        Confirm user email with token.
        
        Args:
            token: Email confirmation token
            
        Returns:
            Dict with confirmation status
            
        Raises:
            AuthenticationError: If confirmation fails
        """
        try:
            # Find confirmation record using admin client
            result = self.admin_client.table("email_confirmations").select("*").eq("token", token).eq("confirmed", False).execute()
            
            if not result.data or len(result.data) == 0:
                raise AuthenticationError("Invalid or expired confirmation token")
            
            confirmation = result.data[0]
            
            # Check if token expired
            expires_at = datetime.fromisoformat(confirmation["expires_at"].replace("Z", "+00:00"))
            if datetime.utcnow().replace(tzinfo=expires_at.tzinfo) > expires_at:
                raise AuthenticationError("Confirmation token has expired")
            
            # Mark as confirmed using admin client
            self.admin_client.table("email_confirmations").update({
                "confirmed": True,
                "confirmed_at": datetime.utcnow().isoformat()
            }).eq("id", confirmation["id"]).execute()
            
            return {
                "message": "Email confirmed successfully. You can now log in.",
                "email": confirmation["email"]
            }
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise AuthenticationError(f"Email confirmation failed: {str(e)}")
    
    async def is_email_confirmed(self, user_id: str) -> bool:
        """
        Check if user's email is confirmed.
        
        Args:
            user_id: User ID
            
        Returns:
            bool: True if email is confirmed
        """
        try:
            result = self.admin_client.table("email_confirmations").select("confirmed").eq("user_id", user_id).eq("confirmed", True).execute()
            return result.data and len(result.data) > 0
        except Exception:
            return False
    
    async def login(self, credentials: UserLogin) -> Dict:
        """
        Authenticate a user and create a session.
        
        Args:
            credentials: User login credentials (email and password)
            
        Returns:
            Dict containing user data and session information
            
        Raises:
            AuthenticationError: If login fails or email not confirmed
        """
        try:
            response = self.client.auth.sign_in_with_password({
                "email": credentials.email,
                "password": credentials.password
            })
            
            if not response.user or not response.session:
                raise AuthenticationError("Login failed: Invalid credentials")
            
            # Check if email is confirmed using optimized query with new index
            # This query benefits from idx_email_confirmations_user_confirmed index
            email_confirmed = await self.is_email_confirmed(response.user.id)
            if not email_confirmed:
                # Sign out the user
                self.client.auth.sign_out()
                raise AuthenticationError("Please confirm your email before logging in")
            
            # Return email_confirmed status in response to cache on client side
            return {
                "user": {
                    "id": response.user.id,
                    "email": response.user.email,
                    "created_at": response.user.created_at,
                    "email_confirmed": True  # Cache confirmation status in session
                },
                "session": {
                    "access_token": response.session.access_token,
                    "refresh_token": response.session.refresh_token,
                    "expires_at": response.session.expires_at
                }
            }
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise AuthenticationError(f"Login failed: {str(e)}")
    
    async def logout(self, access_token: str) -> None:
        """
        Log out a user and invalidate their session.
        
        Args:
            access_token: The user's access token
            
        Raises:
            AuthenticationError: If logout fails
        """
        try:
            # Set the session for the client
            self.client.auth.set_session(access_token, access_token)
            # Sign out
            self.client.auth.sign_out()
        except Exception as e:
            raise AuthenticationError(f"Logout failed: {str(e)}")
    
    async def validate_token(self, access_token: str) -> Dict:
        """
        Validate an access token and return user information.
        
        Args:
            access_token: The access token to validate
            
        Returns:
            Dict containing user information
            
        Raises:
            AuthenticationError: If token is invalid or expired
        """
        try:
            # Get user from token
            response = self.client.auth.get_user(access_token)
            
            if not response.user:
                raise AuthenticationError("Invalid or expired token")
            
            return {
                "id": response.user.id,
                "email": response.user.email,
                "created_at": response.user.created_at
            }
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise AuthenticationError(f"Token validation failed: {str(e)}")
    
    async def refresh_session(self, refresh_token: str) -> Dict:
        """
        Refresh an expired session using a refresh token.
        
        Args:
            refresh_token: The refresh token
            
        Returns:
            Dict containing new session information
            
        Raises:
            AuthenticationError: If refresh fails
        """
        try:
            response = self.client.auth.refresh_session(refresh_token)
            
            if not response.session:
                raise AuthenticationError("Session refresh failed")
            
            return {
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token,
                "expires_at": response.session.expires_at
            }
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise AuthenticationError(f"Session refresh failed: {str(e)}")
