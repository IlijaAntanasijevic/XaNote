"""
Tests for transaction manager and immediate persistence validation.
"""
import pytest
from uuid import uuid4
from unittest.mock import Mock, MagicMock, patch
from app.transaction_manager import (
    TransactionManager,
    TransactionError,
    transaction_scope
)


class TestTransactionManager:
    """Test TransactionManager functionality."""
    
    def test_execute_with_validation_success(self):
        """Test successful operation with validation."""
        mock_client = Mock()
        tm = TransactionManager(mock_client)
        
        # Mock operation and validation
        operation = Mock(return_value="success")
        validation = Mock(return_value=True)
        
        result = tm.execute_with_validation(
            operation=operation,
            validation=validation,
            operation_name="test operation"
        )
        
        assert result == "success"
        operation.assert_called_once()
        validation.assert_called_once()
    
    def test_execute_with_validation_failure(self):
        """Test operation with failed validation."""
        mock_client = Mock()
        tm = TransactionManager(mock_client)
        
        # Mock operation and validation
        operation = Mock(return_value="success")
        validation = Mock(return_value=False)
        
        with pytest.raises(TransactionError) as exc_info:
            tm.execute_with_validation(
                operation=operation,
                validation=validation,
                operation_name="test operation"
            )
        
        assert "validation failed" in str(exc_info.value)
        operation.assert_called_once()
        validation.assert_called_once()
    
    def test_execute_without_validation(self):
        """Test operation without validation."""
        mock_client = Mock()
        tm = TransactionManager(mock_client)
        
        # Mock operation
        operation = Mock(return_value="success")
        
        result = tm.execute_with_validation(
            operation=operation,
            validation=None,
            operation_name="test operation"
        )
        
        assert result == "success"
        operation.assert_called_once()
    
    def test_execute_with_operation_error(self):
        """Test operation that raises an error."""
        mock_client = Mock()
        tm = TransactionManager(mock_client)
        
        # Mock operation that raises error
        operation = Mock(side_effect=Exception("Database error"))
        
        with pytest.raises(TransactionError) as exc_info:
            tm.execute_with_validation(
                operation=operation,
                operation_name="test operation"
            )
        
        assert "Database error" in str(exc_info.value)
        operation.assert_called_once()
    
    def test_verify_record_exists_true(self):
        """Test verifying a record exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "test-id"}]
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_response
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_exists("test_table", "test-id")
        
        assert result is True
        mock_client.table.assert_called_once_with("test_table")
    
    def test_verify_record_exists_false(self):
        """Test verifying a record does not exist."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_response
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_exists("test_table", "test-id")
        
        assert result is False
    
    def test_verify_record_exists_with_filters(self):
        """Test verifying a record exists with additional filters."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "test-id"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.eq.return_value = mock_query
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_exists(
            "test_table", 
            "test-id",
            additional_filters={"user_id": "user-123"}
        )
        
        assert result is True
    
    def test_verify_record_updated_success(self):
        """Test verifying a record was updated correctly."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "test-id", "name": "updated", "value": 42}]
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_response
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_updated(
            "test_table",
            "test-id",
            {"name": "updated", "value": 42}
        )
        
        assert result is True
    
    def test_verify_record_updated_mismatch(self):
        """Test verifying a record update with mismatched values."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "test-id", "name": "old", "value": 10}]
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_response
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_updated(
            "test_table",
            "test-id",
            {"name": "updated", "value": 42}
        )
        
        assert result is False
    
    def test_verify_record_deleted_true(self):
        """Test verifying a record was deleted."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_response
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_deleted("test_table", "test-id")
        
        assert result is True
    
    def test_verify_record_deleted_false(self):
        """Test verifying a record was not deleted (still exists)."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "test-id"}]
        
        mock_table = Mock()
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_response
        mock_client.table.return_value = mock_table
        
        tm = TransactionManager(mock_client)
        
        result = tm.verify_record_deleted("test_table", "test-id")
        
        assert result is False


class TestTransactionScope:
    """Test transaction_scope context manager."""
    
    def test_transaction_scope_success(self):
        """Test successful transaction scope."""
        mock_client = Mock()
        
        with transaction_scope(mock_client) as tm:
            assert isinstance(tm, TransactionManager)
            assert tm.client == mock_client
    
    def test_transaction_scope_with_transaction_error(self):
        """Test transaction scope with TransactionError."""
        mock_client = Mock()
        
        with pytest.raises(TransactionError):
            with transaction_scope(mock_client) as tm:
                raise TransactionError("Test error")
    
    def test_transaction_scope_with_generic_error(self):
        """Test transaction scope with generic error."""
        mock_client = Mock()
        
        with pytest.raises(TransactionError) as exc_info:
            with transaction_scope(mock_client) as tm:
                raise ValueError("Generic error")
        
        assert "Generic error" in str(exc_info.value)
