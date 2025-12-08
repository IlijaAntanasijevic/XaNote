"""
Base repository with common CRUD operations for Supabase.
"""
from typing import Generic, TypeVar, Optional, List, Dict, Any
from uuid import UUID
from supabase import Client
from app.database import get_supabase_client
from app.transaction_manager import TransactionManager, TransactionError
import logging

logger = logging.getLogger(__name__)

# Type variable for model types
T = TypeVar('T')


class BaseRepository(Generic[T]):
    """
    Base repository class providing common CRUD operations for Supabase tables.
    
    This class handles:
    - Supabase client connection management
    - Generic CRUD methods (Create, Read, Update, Delete)
    - Common query patterns
    - Error handling for database operations
    """
    
    def __init__(self, table_name: str, client: Optional[Client] = None):
        """
        Initialize the repository.
        
        Args:
            table_name: Name of the Supabase table
            client: Optional Supabase client instance. If not provided, creates a new one.
        """
        self.table_name = table_name
        self._client = client
        self._transaction_manager = None
    
    @property
    def client(self) -> Client:
        """
        Get or create Supabase client instance.
        
        Note: If no client was provided during initialization, creates one without
        an access token. For RLS-enabled operations, pass a client with the token.
        
        Returns:
            Client: Supabase client
        """
        if self._client is None:
            self._client = get_supabase_client()
        return self._client
    
    @property
    def transaction_manager(self) -> TransactionManager:
        """
        Get or create TransactionManager instance.
        
        Returns:
            TransactionManager: Transaction manager for this repository
        """
        if self._transaction_manager is None:
            self._transaction_manager = TransactionManager(self.client)
        return self._transaction_manager
    
    def create(self, data: Dict[str, Any], validate_persistence: bool = False) -> Dict[str, Any]:
        """
        Create a new record in the table with immediate persistence validation.
        
        Args:
            data: Dictionary containing the record data
            validate_persistence: Whether to validate immediate persistence (default: True)
            
        Returns:
            Dict containing the created record
            
        Raises:
            TransactionError: If the database operation or validation fails
        """
        # Execute the create operation
        response = self.client.table(self.table_name).insert(data).execute()
        
        if not response.data:
            raise TransactionError(f"Failed to create record in {self.table_name}")
        
        result = response.data[0]
        
        # Validate persistence if enabled
        if validate_persistence:
            record_id = result.get("id")
            
            if not record_id:
                raise TransactionError(f"Created record has no ID in {self.table_name}")
            
            # Check if user_id is in the data for additional filtering
            additional_filters = {}
            if "user_id" in data:
                additional_filters["user_id"] = data["user_id"]
            
            # Verify the record was persisted
            if not self.transaction_manager.verify_record_exists(
                self.table_name,
                record_id,
                additional_filters
            ):
                raise TransactionError(
                    f"Record creation validation failed - record not found in {self.table_name}"
                )
        
        return result
    
    def get_by_id(self, record_id: UUID, user_id: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """
        Retrieve a record by its ID.
        
        Args:
            record_id: UUID of the record to retrieve
            user_id: Optional user ID for filtering (enforces data isolation)
            
        Returns:
            Dict containing the record, or None if not found
        """
        query = self.client.table(self.table_name).select("*").eq("id", str(record_id))
        
        if user_id is not None:
            query = query.eq("user_id", str(user_id))
        
        response = query.execute()
        
        if not response.data:
            return None
        
        return response.data[0]
    
    def get_all(self, user_id: Optional[UUID] = None, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve all records, optionally filtered by user_id and additional filters.
        
        Args:
            user_id: Optional user ID for filtering (enforces data isolation)
            filters: Optional dictionary of additional filters (column: value)
            
        Returns:
            List of dictionaries containing the records
        """
        query = self.client.table(self.table_name).select("*")
        
        if user_id is not None:
            query = query.eq("user_id", str(user_id))
        
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        response = query.execute()
        return response.data if response.data else []
    
    def update(
        self, 
        record_id: UUID, 
        data: Dict[str, Any], 
        user_id: Optional[UUID] = None,
        validate_persistence: bool = False
    ) -> Optional[Dict[str, Any]]:
        """
        Update a record by its ID with immediate persistence validation.
        
        Args:
            record_id: UUID of the record to update
            data: Dictionary containing the fields to update
            user_id: Optional user ID for filtering (enforces data isolation)
            validate_persistence: Whether to validate immediate persistence (default: True)
            
        Returns:
            Dict containing the updated record, or None if not found
            
        Raises:
            TransactionError: If the database operation or validation fails
        """
        # Execute the update operation
        query = self.client.table(self.table_name).update(data).eq("id", str(record_id))
        
        if user_id is not None:
            query = query.eq("user_id", str(user_id))
        
        response = query.execute()
        
        if not response.data:
            return None
        
        result = response.data[0]
        
        # Validate persistence if enabled
        if validate_persistence:
            additional_filters = {}
            if user_id is not None:
                additional_filters["user_id"] = str(user_id)
            
            # Verify the record was updated with expected values
            if not self.transaction_manager.verify_record_updated(
                self.table_name,
                str(record_id),
                data,
                additional_filters
            ):
                raise TransactionError(
                    f"Record update validation failed - changes not persisted in {self.table_name}"
                )
        
        return result
    
    def delete(
        self, 
        record_id: UUID, 
        user_id: Optional[UUID] = None,
        validate_persistence: bool = False
    ) -> bool:
        """
        Delete a record by its ID with immediate persistence validation.
        
        Args:
            record_id: UUID of the record to delete
            user_id: Optional user ID for filtering (enforces data isolation)
            validate_persistence: Whether to validate immediate persistence (default: True)
            
        Returns:
            True if the record was deleted, False if not found
            
        Raises:
            TransactionError: If the database operation or validation fails
        """
        # Execute the delete operation
        query = self.client.table(self.table_name).delete().eq("id", str(record_id))
        
        if user_id is not None:
            query = query.eq("user_id", str(user_id))
        
        response = query.execute()
        
        # Supabase returns the deleted records in response.data
        result = len(response.data) > 0 if response.data else False
        
        # Validate persistence if enabled and deletion succeeded
        if validate_persistence and result:
            additional_filters = {}
            if user_id is not None:
                additional_filters["user_id"] = str(user_id)
            
            # Verify the record was deleted (does not exist)
            if not self.transaction_manager.verify_record_deleted(
                self.table_name,
                str(record_id),
                additional_filters
            ):
                raise TransactionError(
                    f"Record deletion validation failed - record still exists in {self.table_name}"
                )
        
        return result
    
    def exists(self, record_id: UUID, user_id: Optional[UUID] = None) -> bool:
        """
        Check if a record exists by its ID.
        
        Args:
            record_id: UUID of the record to check
            user_id: Optional user ID for filtering (enforces data isolation)
            
        Returns:
            True if the record exists, False otherwise
        """
        return self.get_by_id(record_id, user_id) is not None
    
    def count(self, user_id: Optional[UUID] = None, filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Count records, optionally filtered by user_id and additional filters.
        
        Args:
            user_id: Optional user ID for filtering (enforces data isolation)
            filters: Optional dictionary of additional filters (column: value)
            
        Returns:
            Number of records matching the criteria
        """
        query = self.client.table(self.table_name).select("id", count="exact")
        
        if user_id is not None:
            query = query.eq("user_id", str(user_id))
        
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        response = query.execute()
        return response.count if response.count is not None else 0
