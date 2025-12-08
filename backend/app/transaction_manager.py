"""
Transaction management for database operations.

This module provides transaction management capabilities to ensure
immediate data persistence and proper error handling.
"""
from typing import Optional, Callable, Any, TypeVar
from contextlib import contextmanager
from supabase import Client
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


class TransactionError(Exception):
    """Exception raised when a transaction fails."""
    pass


class TransactionManager:
    """
    Manages database transactions to ensure immediate persistence.
    
    Note: Supabase/PostgreSQL handles transactions at the database level.
    Each operation is atomic by default. This manager provides:
    - Validation that writes are immediately persisted
    - Error handling and logging
    - Verification of data consistency
    """
    
    def __init__(self, client: Client):
        """
        Initialize TransactionManager.
        
        Args:
            client: Supabase client instance
        """
        self.client = client
    
    def execute_with_validation(
        self,
        operation: Callable[[], T],
        validation: Optional[Callable[[], bool]] = None,
        operation_name: str = "database operation"
    ) -> T:
        """
        Execute a database operation and optionally validate immediate persistence.
        
        Args:
            operation: Function that performs the database operation
            validation: Optional function to validate the operation succeeded
            operation_name: Name of the operation for logging
            
        Returns:
            Result of the operation
            
        Raises:
            TransactionError: If the operation or validation fails
        """
        try:
            # Execute the operation
            logger.debug(f"Executing {operation_name}")
            result = operation()
            
            # Validate if validation function provided
            if validation:
                logger.debug(f"Validating {operation_name}")
                if not validation():
                    raise TransactionError(
                        f"{operation_name} validation failed - data not persisted correctly"
                    )
            
            logger.debug(f"{operation_name} completed successfully")
            return result
            
        except TransactionError:
            # Re-raise transaction errors
            raise
        except Exception as e:
            # Wrap other exceptions
            logger.error(f"{operation_name} failed: {str(e)}")
            raise TransactionError(f"{operation_name} failed: {str(e)}") from e
    
    def verify_record_exists(
        self,
        table_name: str,
        record_id: str,
        additional_filters: Optional[dict] = None
    ) -> bool:
        """
        Verify that a record exists in the database (immediate persistence check).
        
        Args:
            table_name: Name of the table
            record_id: ID of the record to verify
            additional_filters: Optional additional filters (e.g., user_id)
            
        Returns:
            True if record exists, False otherwise
        """
        try:
            query = self.client.table(table_name).select("id").eq("id", record_id)
            
            if additional_filters:
                for key, value in additional_filters.items():
                    query = query.eq(key, value)
            
            response = query.execute()
            return bool(response.data and len(response.data) > 0)
            
        except Exception as e:
            logger.error(f"Failed to verify record existence: {str(e)}")
            return False
    
    def verify_record_updated(
        self,
        table_name: str,
        record_id: str,
        expected_values: dict,
        additional_filters: Optional[dict] = None
    ) -> bool:
        """
        Verify that a record was updated with expected values.
        
        Args:
            table_name: Name of the table
            record_id: ID of the record to verify
            expected_values: Dictionary of field names and expected values
            additional_filters: Optional additional filters (e.g., user_id)
            
        Returns:
            True if record has expected values, False otherwise
        """
        try:
            query = self.client.table(table_name).select("*").eq("id", record_id)
            
            if additional_filters:
                for key, value in additional_filters.items():
                    query = query.eq(key, value)
            
            response = query.execute()
            
            if not response.data or len(response.data) == 0:
                return False
            
            record = response.data[0]
            
            # Check all expected values
            for key, expected_value in expected_values.items():
                if key not in record or record[key] != expected_value:
                    logger.warning(
                        f"Field {key} mismatch: expected {expected_value}, "
                        f"got {record.get(key)}"
                    )
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to verify record update: {str(e)}")
            return False
    
    def verify_record_deleted(
        self,
        table_name: str,
        record_id: str,
        additional_filters: Optional[dict] = None
    ) -> bool:
        """
        Verify that a record was deleted (does not exist).
        
        Args:
            table_name: Name of the table
            record_id: ID of the record to verify deletion
            additional_filters: Optional additional filters (e.g., user_id)
            
        Returns:
            True if record does not exist, False if it still exists
        """
        return not self.verify_record_exists(table_name, record_id, additional_filters)


@contextmanager
def transaction_scope(client: Client):
    """
    Context manager for transaction scope.
    
    Note: Supabase/PostgreSQL operations are atomic by default.
    This context manager provides a consistent interface for
    transaction management and error handling.
    
    Usage:
        with transaction_scope(client) as tm:
            result = tm.execute_with_validation(
                operation=lambda: create_record(),
                validation=lambda: verify_record()
            )
    
    Args:
        client: Supabase client instance
        
    Yields:
        TransactionManager instance
    """
    tm = TransactionManager(client)
    try:
        yield tm
    except TransactionError:
        # Transaction errors are already logged
        raise
    except Exception as e:
        logger.error(f"Unexpected error in transaction scope: {str(e)}")
        raise TransactionError(f"Transaction failed: {str(e)}") from e
