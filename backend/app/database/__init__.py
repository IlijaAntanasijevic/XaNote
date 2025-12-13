"""Database package for connection management."""
from app.database.connection_pool import ConnectionPool, get_connection_pool, ConnectionPoolExhausted

# Re-export functions from parent database.py module
# This is needed because we have both app/database.py and app/database/ package
import importlib.util
import os

# Load database.py from parent directory
_db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.py')
_spec = importlib.util.spec_from_file_location("_database_module", _db_path)
_database_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_database_module)

# Re-export the functions
get_supabase_client = _database_module.get_supabase_client
get_supabase_client_async = _database_module.get_supabase_client_async
get_supabase_admin_client = _database_module.get_supabase_admin_client
return_supabase_client = _database_module.return_supabase_client

__all__ = [
    'ConnectionPool', 
    'get_connection_pool', 
    'ConnectionPoolExhausted',
    'get_supabase_client',
    'get_supabase_client_async',
    'get_supabase_admin_client',
    'return_supabase_client'
]
