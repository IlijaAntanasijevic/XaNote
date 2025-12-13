"""
Database connection and client management with connection pooling
"""
from supabase import create_client, Client
from typing import Optional
from app.config import get_settings
from app.database.connection_pool import ConnectionPool

# Global connection pool instance
_connection_pool: Optional[ConnectionPool] = None


def get_connection_pool() -> ConnectionPool:
    """
    Get the global connection pool instance.
    
    Creates the pool on first access (lazy initialization).
    
    Returns:
        ConnectionPool: The global connection pool
    """
    global _connection_pool
    if _connection_pool is None:
        _connection_pool = ConnectionPool(max_connections=10)
    return _connection_pool


def get_supabase_client(access_token: Optional[str] = None) -> Client:
    """
    Get a Supabase client (synchronous version for initialization).
    
    Creates a new client for each request. Used for service initialization
    where async is not available.
    
    Args:
        access_token: Optional JWT access token for RLS-enabled operations
    
    Returns:
        Client: Supabase client
    """
    settings = get_settings()
    client = create_client(settings.supabase_url, settings.supabase_key)
    
    if access_token:
        client.postgrest.auth(access_token)
    
    return client


async def get_supabase_client_async(access_token: Optional[str] = None) -> Client:
    """
    Get a Supabase client from the connection pool (async version).
    
    Reuses existing clients from the pool when available, improving performance
    by avoiding connection setup costs.
    
    Args:
        access_token: Optional JWT access token for RLS-enabled operations
    
    Returns:
        Client: Supabase client from the pool
    """
    pool = get_connection_pool()
    return await pool.get_client(access_token)


async def return_supabase_client(client: Client) -> None:
    """
    Return a Supabase client to the connection pool.
    
    Returns the client to the pool for reuse by other requests.
    
    Args:
        client: Supabase client to return to the pool
    """
    pool = get_connection_pool()
    await pool.return_client(client)


def get_supabase_admin_client() -> Client:
    """
    Create and return a Supabase admin client with service role key.
    
    Note: Admin clients are not pooled as they are used less frequently
    and have elevated privileges.
    
    Returns:
        Client: Supabase admin client
    """
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_service_key)
