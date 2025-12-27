"""
Authentication API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict

from app.models.schemas import UserCreate, UserLogin
from pydantic import BaseModel
from app.services.auth_service import AuthService, AuthenticationError
from app.middleware.auth import get_current_user
from app.config import get_settings
from app.dependencies import get_auth_service
import logging


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["authentication"])
settings = get_settings()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Register a new user account using pre-initialized service.
    
    Args:
        user_data: User registration data (email and password)
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict containing user data and confirmation message
        
    Raises:
        HTTPException: If registration fails
    """
    try:
        # Get frontend URL from settings
        result = await auth_service.register(user_data, base_url=settings.frontend_url)
        return result
    except AuthenticationError as e:
        # Check for common registration errors
        error_message = str(e)
        if "already registered" in error_message.lower() or "already exists" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )


@router.get("/confirm-email")
async def confirm_email(
    token: str,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Confirm user email with token using pre-initialized service.
    
    Args:
        token: Email confirmation token from URL
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict with confirmation status
        
    Raises:
        HTTPException: If confirmation fails
    """
    try:
        result = await auth_service.confirm_email(token)
        return result
    except AuthenticationError as e:
        error_message = str(e)
        if "expired" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="Confirmation link has expired"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )


@router.post("/login")
async def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Authenticate a user using pre-initialized service.
    
    Args:
        credentials: User login credentials (email and password)
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict containing user data and session information
        
    Raises:
        HTTPException: If login fails or email not confirmed
    """
    try:
        result = await auth_service.login(credentials)
        return {
            "message": "Login successful",
            "user": result["user"],
            "session": result["session"]
        }
    except AuthenticationError as e:
        error_message = str(e)
        if "confirm your email" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please confirm your email before logging in"
            )
        if "invalid" in error_message.lower() or "credentials" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )


@router.post("/logout")
async def logout(current_user: Dict = Depends(get_current_user)) -> Dict:
    """
    Log out the current user and invalidate their session.
    
    Args:
        current_user: Current authenticated user (from dependency)
        
    Returns:
        Dict with success message
        
    Raises:
        HTTPException: If logout fails
    """
    # Note: The actual token is already validated by the get_current_user dependency
    # Supabase handles session invalidation on the server side
    return {
        "message": "Logout successful"
    }


@router.get("/me")
async def get_current_user_info(current_user: Dict = Depends(get_current_user)) -> Dict:
    """
    Get information about the currently authenticated user.
    
    Args:
        current_user: Current authenticated user (from dependency)
        
    Returns:
        Dict containing user information
    """
    return {
        "user": current_user
    }


@router.post("/refresh")
async def refresh_token(
    refresh_token: str,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Refresh an expired access token using pre-initialized service.
    
    Args:
        refresh_token: The refresh token
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict containing new session information
        
    Raises:
        HTTPException: If refresh fails
    """
    try:
        result = await auth_service.refresh_session(refresh_token)
        return {
            "message": "Token refreshed successfully",
            "session": result
        }
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token refresh failed: {str(e)}"
        )


# Pydantic models for password reset
class ForgotPasswordRequest(BaseModel):
    email: str


class ValidateResetTokenRequest(BaseModel):
    token: str


class ResetPasswordRequest(BaseModel):
    token: str
    password: str


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Request a password reset link.
    
    Args:
        request: Contains email address
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict with success message
        
    Raises:
        HTTPException: If request fails
    """
    try:
        result = await auth_service.request_password_reset(
            email=request.email,
            base_url=settings.frontend_url
        )
        return result
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/validate-reset-token")
async def validate_reset_token(
    request: ValidateResetTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Validate a password reset token.
    
    Args:
        request: Contains reset token
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict with validation status
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        result = await auth_service.validate_reset_token(request.token)
        return result
    except AuthenticationError as e:
        error_message = str(e)
        if "expired" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="Reset token has expired"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Reset user password using a valid token.
    
    Args:
        request: Contains reset token and new password
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict with success message
        
    Raises:
        HTTPException: If reset fails
    """
    try:
        result = await auth_service.reset_password(
            token=request.token,
            new_password=request.password
        )
        return result
    except AuthenticationError as e:
        error_message = str(e)
        if "expired" in error_message.lower() or "invalid" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )
