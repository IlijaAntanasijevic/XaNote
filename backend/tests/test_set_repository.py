"""
Tests for the SetRepository.
"""
import pytest
from decimal import Decimal
from uuid import uuid4
from unittest.mock import Mock
from app.repositories.set_repository import SetRepository


class TestSetRepository:
    """Test suite for SetRepository class."""
    
    def test_repository_initialization(self):
        """Test that SetRepository initializes with correct table name."""
        repo = SetRepository()
        assert repo.table_name == "exercise_sets"
    
    def test_repository_with_custom_client(self):
        """Test that repository can use a custom client."""
        mock_client = Mock()
        repo = SetRepository(client=mock_client)
        assert repo._client == mock_client
    
    def test_create_set(self):
        """Test creating an exercise set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "session_exercise_id": "se-1",
            "set_number": 1,
            "weight": 100.0,
            "reps": 10,
            "created_at": "2024-01-01T10:00:00",
            "updated_at": "2024-01-01T10:00:00"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.create_set(session_exercise_id, 1, Decimal("100.0"), 10)
        
        assert result["set_number"] == 1
        assert result["weight"] == 100.0
        assert result["reps"] == 10
        mock_client.table.assert_called_with("exercise_sets")
    
    def test_create_set_with_decimal_weight(self):
        """Test creating a set with decimal weight."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "weight": 62.5,
            "reps": 8
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.create_set(session_exercise_id, 1, Decimal("62.5"), 8)
        
        assert result["weight"] == 62.5
        assert result["reps"] == 8
    
    def test_get_set_by_id(self):
        """Test retrieving a set by ID."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "set_number": 1,
            "weight": 100.0,
            "reps": 10
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.get_set_by_id(set_id)
        
        assert result is not None
        assert result["set_number"] == 1
        assert result["weight"] == 100.0
    
    def test_get_set_by_id_not_found(self):
        """Test get_set_by_id returns None when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.get_set_by_id(set_id)
        
        assert result is None
    
    def test_get_sets_by_session_exercise(self):
        """Test retrieving all sets for a session exercise."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "set-1", "set_number": 1, "weight": 100.0, "reps": 10},
            {"id": "set-2", "set_number": 2, "weight": 100.0, "reps": 9},
            {"id": "set-3", "set_number": 3, "weight": 100.0, "reps": 8}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_sets_by_session_exercise(session_exercise_id)
        
        assert len(result) == 3
        assert result[0]["set_number"] == 1
        assert result[1]["set_number"] == 2
        assert result[2]["set_number"] == 3
    
    def test_get_sets_by_session_exercise_ordered(self):
        """Test that sets are ordered by set_number."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "set-1", "set_number": 1},
            {"id": "set-2", "set_number": 2},
            {"id": "set-3", "set_number": 3}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_sets_by_session_exercise(session_exercise_id, order_by_set_number=True)
        
        # Verify order method was called with set_number
        mock_client.table.return_value.select.return_value.eq.return_value.order.assert_called_once_with("set_number")
    
    def test_get_sets_by_session_exercise_unordered(self):
        """Test retrieving sets without ordering."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "set-1", "set_number": 1},
            {"id": "set-2", "set_number": 2}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_sets_by_session_exercise(session_exercise_id, order_by_set_number=False)
        
        assert len(result) == 2
    
    def test_get_sets_by_session_exercise_empty(self):
        """Test get_sets_by_session_exercise returns empty list when no sets exist."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_sets_by_session_exercise(session_exercise_id)
        
        assert result == []
    
    def test_get_latest_set(self):
        """Test retrieving the most recent set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-3",
            "set_number": 3,
            "weight": 105.0,
            "reps": 8
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_latest_set(session_exercise_id)
        
        assert result is not None
        assert result["set_number"] == 3
        assert result["weight"] == 105.0
        # Verify order was called with desc=True
        mock_client.table.return_value.select.return_value.eq.return_value.order.assert_called_once_with("set_number", desc=True)
    
    def test_get_latest_set_none(self):
        """Test get_latest_set returns None when no sets exist."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_latest_set(session_exercise_id)
        
        assert result is None
    
    def test_get_next_set_number_first_set(self):
        """Test get_next_set_number returns 1 for first set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_next_set_number(session_exercise_id)
        
        assert result == 1
    
    def test_get_next_set_number_subsequent_set(self):
        """Test get_next_set_number returns correct number for subsequent sets."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-3",
            "set_number": 3
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.get_next_set_number(session_exercise_id)
        
        assert result == 4
    
    def test_update_set_weight_only(self):
        """Test updating only the weight of a set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "weight": 110.0,
            "reps": 10
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.update_set(set_id, weight=Decimal("110.0"))
        
        assert result is not None
        assert result["weight"] == 110.0
    
    def test_update_set_reps_only(self):
        """Test updating only the reps of a set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "weight": 100.0,
            "reps": 12
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.update_set(set_id, reps=12)
        
        assert result is not None
        assert result["reps"] == 12
    
    def test_update_set_both_weight_and_reps(self):
        """Test updating both weight and reps of a set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "weight": 115.0,
            "reps": 8
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.update_set(set_id, weight=Decimal("115.0"), reps=8)
        
        assert result is not None
        assert result["weight"] == 115.0
        assert result["reps"] == 8
    
    def test_update_set_no_changes(self):
        """Test update_set with no changes returns current set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "set-123",
            "weight": 100.0,
            "reps": 10
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.update_set(set_id)
        
        assert result is not None
        # Should call get_set_by_id instead of update
        mock_client.table.return_value.select.assert_called()
    
    def test_update_set_not_found(self):
        """Test update_set returns None when set not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.update_set(set_id, weight=Decimal("110.0"))
        
        assert result is None
    
    def test_delete_set(self):
        """Test deleting a set."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "set-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.delete_set(set_id)
        
        assert result is True
    
    def test_delete_set_not_found(self):
        """Test delete_set returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.delete_set(set_id)
        
        assert result is False
    
    def test_reorder_sets(self):
        """Test reordering sets."""
        mock_client = Mock()
        
        # Mock responses for each update
        mock_response_1 = Mock()
        mock_response_1.data = [{"id": "set-2", "set_number": 1}]
        
        mock_response_2 = Mock()
        mock_response_2.data = [{"id": "set-1", "set_number": 2}]
        
        mock_response_3 = Mock()
        mock_response_3.data = [{"id": "set-3", "set_number": 3}]
        
        mock_query = Mock()
        mock_query.execute.side_effect = [mock_response_1, mock_response_2, mock_response_3]
        mock_client.table.return_value.update.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        set_ids = [uuid4(), uuid4(), uuid4()]
        result = repo.reorder_sets(session_exercise_id, set_ids)
        
        assert len(result) == 3
        assert result[0]["set_number"] == 1
        assert result[1]["set_number"] == 2
        assert result[2]["set_number"] == 3
    
    def test_reorder_sets_empty_list(self):
        """Test reordering with empty list."""
        mock_client = Mock()
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.reorder_sets(session_exercise_id, [])
        
        assert result == []
    
    def test_count_sets(self):
        """Test counting sets for a session exercise."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 5
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.count_sets(session_exercise_id)
        
        assert result == 5
    
    def test_count_sets_zero(self):
        """Test count_sets returns 0 when no sets exist."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 0
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.count_sets(session_exercise_id)
        
        assert result == 0
    
    def test_set_exists(self):
        """Test checking if a set exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "set-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.set_exists(set_id)
        
        assert result is True
    
    def test_set_not_exists(self):
        """Test set_exists returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        set_id = uuid4()
        result = repo.set_exists(set_id)
        
        assert result is False
    
    def test_delete_all_sets_for_session_exercise(self):
        """Test deleting all sets for a session exercise."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "set-1"},
            {"id": "set-2"},
            {"id": "set-3"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.delete_all_sets_for_session_exercise(session_exercise_id)
        
        assert result == 3
    
    def test_delete_all_sets_for_session_exercise_none(self):
        """Test delete_all_sets_for_session_exercise returns 0 when no sets exist."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = SetRepository(client=mock_client)
        session_exercise_id = uuid4()
        result = repo.delete_all_sets_for_session_exercise(session_exercise_id)
        
        assert result == 0
