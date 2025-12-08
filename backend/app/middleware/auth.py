"""
Authentication middleware for protecting routes.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Tuple

from app.services.auth_service import AuthService, AuthenticationError


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict:
    """
    Dependency to get the current authenticated user from the access token.
    
    Args:
        credentials: HTTP Bearer token credentials
        
    Returns:
        Dict containing user information
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    auth_service = AuthService()
    
    try:
        user = await auth_service.validate_token(credentials.credentials)
        return user
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user_id(
    current_user: Dict = Depends(get_current_user)
) -> str:
    """
    Dependency to extract just the user ID from the current user.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User ID as string
    """
    return current_user["id"]


async def get_user_context(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Tuple[str, str]:
    """
    Dependency to get both user ID and access token for RLS-enabled operations.
    
    Args:
        credentials: HTTP Bearer token credentials
        
    Returns:
        Tuple of (user_id, access_token)
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    auth_service = AuthService()
    
    try:
        user = await auth_service.validate_token(credentials.credentials)
        return user["id"], credentials.credentials
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
