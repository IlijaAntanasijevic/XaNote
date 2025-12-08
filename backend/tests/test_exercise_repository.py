"""
Tests for the ExerciseRepository.
"""
import pytest
from uuid import uuid4
from unittest.mock import Mock
from app.repositories.exercise_repository import ExerciseRepository


class TestExerciseRepository:
    """Test suite for ExerciseRepository class."""
    
    def test_repository_initialization(self):
        """Test that ExerciseRepository initializes with correct table name."""
        repo = ExerciseRepository()
        assert repo.table_name == "exercises"
    
    def test_repository_with_custom_client(self):
        """Test that repository can use a custom client."""
        mock_client = Mock()
        repo = ExerciseRepository(client=mock_client)
        assert repo._client == mock_client
    
    def test_create_exercise(self):
        """Test creating an exercise."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "123",
            "user_id": "user-1",
            "name": "Bench Press",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.create_exercise(user_id, "Bench Press")
        
        assert result["name"] == "Bench Press"
        assert result["user_id"] == "user-1"
        mock_client.table.assert_called_with("exercises")
    
    def test_create_exercise_strips_whitespace(self):
        """Test that create_exercise strips whitespace from name."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "123",
            "user_id": "user-1",
            "name": "Squat",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.create_exercise(user_id, "  Squat  ")
        
        # Verify that the insert was called with stripped name
        insert_call = mock_client.table.return_value.insert.call_args
        assert insert_call[0][0]["name"] == "Squat"
    
    def test_get_exercise_by_id(self):
        """Test retrieving an exercise by ID."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "123",
            "user_id": "user-1",
            "name": "Deadlift",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.get_exercise_by_id(exercise_id, user_id)
        
        assert result is not None
        assert result["name"] == "Deadlift"
    
    def test_get_exercise_by_id_not_found(self):
        """Test get_exercise_by_id returns None when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.get_exercise_by_id(exercise_id, user_id)
        
        assert result is None
    
    def test_get_all_exercises_alphabetically(self):
        """Test retrieving all exercises sorted alphabetically."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "name": "Bench Press"},
            {"id": "2", "name": "Deadlift"},
            {"id": "3", "name": "Squat"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_all_exercises(user_id, sort_alphabetically=True)
        
        assert len(result) == 3
        # Verify order method was called with "name"
        mock_client.table.return_value.select.return_value.eq.return_value.order.assert_called_once_with("name")
    
    def test_get_all_exercises_without_sorting(self):
        """Test retrieving all exercises without sorting."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "name": "Squat"},
            {"id": "2", "name": "Bench Press"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_all_exercises(user_id, sort_alphabetically=False)
        
        assert len(result) == 2
    
    def test_update_exercise(self):
        """Test updating an exercise name."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "123",
            "user_id": "user-1",
            "name": "Updated Exercise",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-02T00:00:00"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.update_exercise(exercise_id, user_id, "Updated Exercise")
        
        assert result is not None
        assert result["name"] == "Updated Exercise"
    
    def test_update_exercise_strips_whitespace(self):
        """Test that update_exercise strips whitespace from name."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "123",
            "name": "Clean Exercise"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.update_exercise(exercise_id, user_id, "  Clean Exercise  ")
        
        # Verify that the update was called with stripped name
        update_call = mock_client.table.return_value.update.call_args
        assert update_call[0][0]["name"] == "Clean Exercise"
    
    def test_delete_exercise(self):
        """Test deleting an exercise."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.delete_exercise(exercise_id, user_id)
        
        assert result is True
    
    def test_delete_exercise_not_found(self):
        """Test delete_exercise returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.delete_exercise(exercise_id, user_id)
        
        assert result is False
    
    def test_search_exercises(self):
        """Test searching exercises by name."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "name": "Bench Press"},
            {"id": "2", "name": "Incline Bench Press"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.ilike.return_value.order.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.search_exercises(user_id, "bench")
        
        assert len(result) == 2
        # Verify ilike was called with the correct pattern
        mock_client.table.return_value.select.return_value.eq.return_value.ilike.assert_called_once_with("name", "%bench%")
    
    def test_search_exercises_without_sorting(self):
        """Test searching exercises without alphabetical sorting."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "name": "Squat"},
            {"id": "2", "name": "Front Squat"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.ilike.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.search_exercises(user_id, "squat", sort_alphabetically=False)
        
        assert len(result) == 2
    
    def test_search_exercises_no_results(self):
        """Test search returns empty list when no matches found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.ilike.return_value.order.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.search_exercises(user_id, "nonexistent")
        
        assert result == []
    
    def test_exercise_exists(self):
        """Test checking if an exercise exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.exercise_exists(exercise_id, user_id)
        
        assert result is True
    
    def test_exercise_not_exists(self):
        """Test exercise_exists returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        exercise_id = uuid4()
        user_id = uuid4()
        result = repo.exercise_exists(exercise_id, user_id)
        
        assert result is False
    
    def test_count_exercises(self):
        """Test counting exercises for a user."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 10
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = ExerciseRepository(client=mock_client)
        user_id = uuid4()
        result = repo.count_exercises(user_id)
        
        assert result == 10
