"""
Database connection and client management
"""
from supabase import create_client, Client
from typing import Optional
from app.config import get_settings


def get_supabase_client(access_token: Optional[str] = None) -> Client:
    """
    Create and return a Supabase client instance
    
    Args:
        access_token: Optional JWT access token for RLS-enabled operations
    
    Returns:
        Client: Supabase client
    """
    settings = get_settings()
    client = create_client(settings.supabase_url, settings.supabase_key)
    
    # If access token is provided, set it for RLS policies
    if access_token:
        client.postgrest.auth(access_token)
    
    return client


def get_supabase_admin_client() -> Client:
    """
    Create and return a Supabase admin client with service role key
    
    Returns:
        Client: Supabase admin client
    """
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_service_key)
