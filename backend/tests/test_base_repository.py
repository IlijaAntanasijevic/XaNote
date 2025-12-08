"""
Tests for the base repository.
"""
import pytest
from uuid import uuid4
from unittest.mock import Mock, MagicMock
from app.repositories.base import BaseRepository


class TestBaseRepository:
    """Test suite for BaseRepository class."""
    
    def test_repository_initialization(self):
        """Test that repository initializes with table name."""
        repo = BaseRepository(table_name="test_table")
        assert repo.table_name == "test_table"
    
    def test_repository_with_custom_client(self):
        """Test that repository can use a custom client."""
        mock_client = Mock()
        repo = BaseRepository(table_name="test_table", client=mock_client)
        assert repo._client == mock_client
        assert repo.client == mock_client
    
    def test_create_method_structure(self):
        """Test that create method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'create')
        assert callable(repo.create)
    
    def test_get_by_id_method_structure(self):
        """Test that get_by_id method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'get_by_id')
        assert callable(repo.get_by_id)
    
    def test_get_all_method_structure(self):
        """Test that get_all method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'get_all')
        assert callable(repo.get_all)
    
    def test_update_method_structure(self):
        """Test that update method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'update')
        assert callable(repo.update)
    
    def test_delete_method_structure(self):
        """Test that delete method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'delete')
        assert callable(repo.delete)
    
    def test_exists_method_structure(self):
        """Test that exists method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'exists')
        assert callable(repo.exists)
    
    def test_count_method_structure(self):
        """Test that count method exists and has correct signature."""
        repo = BaseRepository(table_name="test_table")
        assert hasattr(repo, 'count')
        assert callable(repo.count)
    
    def test_create_with_mock_client(self):
        """Test create method with mocked Supabase client."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123", "name": "test"}]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        result = repo.create({"name": "test"})
        
        assert result == {"id": "123", "name": "test"}
        mock_client.table.assert_called_once_with("test_table")
    
    def test_get_by_id_with_mock_client(self):
        """Test get_by_id method with mocked Supabase client."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123", "name": "test"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.get_by_id(test_id)
        
        assert result == {"id": "123", "name": "test"}
    
    def test_get_by_id_not_found(self):
        """Test get_by_id returns None when record not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.get_by_id(test_id)
        
        assert result is None
    
    def test_get_all_with_mock_client(self):
        """Test get_all method with mocked Supabase client."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "1", "name": "test1"}, {"id": "2", "name": "test2"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        result = repo.get_all()
        
        assert len(result) == 2
        assert result[0]["name"] == "test1"
    
    def test_update_with_mock_client(self):
        """Test update method with mocked Supabase client."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123", "name": "updated"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.update(test_id, {"name": "updated"})
        
        assert result == {"id": "123", "name": "updated"}
    
    def test_delete_with_mock_client(self):
        """Test delete method with mocked Supabase client."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.delete(test_id)
        
        assert result is True
    
    def test_delete_not_found(self):
        """Test delete returns False when record not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.delete(test_id)
        
        assert result is False
    
    def test_exists_returns_true(self):
        """Test exists returns True when record exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.exists(test_id)
        
        assert result is True
    
    def test_exists_returns_false(self):
        """Test exists returns False when record doesn't exist."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        test_id = uuid4()
        result = repo.exists(test_id)
        
        assert result is False
    
    def test_count_with_mock_client(self):
        """Test count method with mocked Supabase client."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 5
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value = mock_query
        
        repo = BaseRepository(table_name="test_table", client=mock_client)
        result = repo.count()
        
        assert result == 5
