"""
Authentication middleware for protecting routes.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Tuple, Generator
from supabase import Client
from contextlib import contextmanager

from app.services.auth_service import AuthService, AuthenticationError
from app.database import get_supabase_client, return_supabase_client
from app.dependencies import get_auth_service


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> Dict:
    """
    Dependency to get the current authenticated user from the access token.
    
    Args:
        credentials: HTTP Bearer token credentials
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Dict containing user information
        
    Raises:
        HTTPException: If token is invalid or expired
    """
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
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> Tuple[str, str]:
    """
    Dependency to get both user ID and access token for RLS-enabled operations.
    
    Args:
        credentials: HTTP Bearer token credentials
        auth_service: Pre-initialized AuthService from container
        
    Returns:
        Tuple of (user_id, access_token)
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        user = await auth_service.validate_token(credentials.credentials)
        return user["id"], credentials.credentials
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@contextmanager
def get_pooled_client(access_token: str = None):
    """
    Context manager to get a Supabase client.
    
    Args:
        access_token: Optional JWT access token for RLS-enabled operations
        
    Yields:
        Client: Supabase client
        
    Example:
        @router.get("/items")
        async def get_items(user_context: Tuple[str, str] = Depends(get_user_context)):
            user_id, access_token = user_context
            with get_pooled_client(access_token) as client:
                service = ItemService(client=client)
                return await service.get_all_items(user_id)
    """
    client = get_supabase_client(access_token)
    try:
        yield client
    finally:
        return_supabase_client(client)
