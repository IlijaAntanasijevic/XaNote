"""
Tests for the ExerciseService.
"""
import pytest
from uuid import uuid4
from unittest.mock import Mock, AsyncMock
from app.services.exercise_service import ExerciseService, ExerciseNotFoundError
from app.models.schemas import ExerciseCreate, ExerciseUpdate


class TestExerciseService:
    """Test suite for ExerciseService class."""
    
    @pytest.mark.asyncio
    async def test_create_exercise(self):
        """Test creating an exercise."""
        mock_repo = Mock()
        mock_repo.create_exercise.return_value = {
            "id": "123",
            "user_id": "user-1",
            "name": "Bench Press",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }
        
        service = ExerciseService()
        service.repository = mock_repo
        
        user_id = uuid4()
        exercise_data = ExerciseCreate(name="Bench Press")
        result = await service.create_exercise(user_id, exercise_data)
        
        assert result["name"] == "Bench Press"
        mock_repo.create_exercise.assert_called_once_with(user_id, "Bench Press")
    
    @pytest.mark.asyncio
    async def test_get_exercise(self):
        """Test retrieving an exercise by ID."""
        mock_repo = Mock()
        mock_repo.get_exercise_by_id.return_value = {
            "id": "123",
            "user_id": "user-1",
            "name": "Squat",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }
        
        service = ExerciseService()
        service.repository = mock_repo
        
        exercise_id = uuid4()
        user_id = uuid4()
        result = await service.get_exercise(exercise_id, user_id)
        
        assert result["name"] == "Squat"
        mock_repo.get_exercise_by_id.assert_called_once_with(exercise_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_exercise_not_found(self):
        """Test get_exercise raises ExerciseNotFoundError when not found."""
        mock_repo = Mock()
        mock_repo.get_exercise_by_id.return_value = None
        
        service = ExerciseService()
        service.repository = mock_repo
        
        exercise_id = uuid4()
        user_id = uuid4()
        
        with pytest.raises(ExerciseNotFoundError):
            await service.get_exercise(exercise_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_all_exercises(self):
        """Test retrieving all exercises."""
        mock_repo = Mock()
        mock_repo.get_all_exercises.return_value = [
            {"id": "1", "name": "Bench Press"},
            {"id": "2", "name": "Deadlift"},
            {"id": "3", "name": "Squat"}
        ]
        
        service = ExerciseService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.get_all_exercises(user_id)
        
        assert len(result) == 3
        mock_repo.get_all_exercises.assert_called_once_with(user_id, sort_alphabetically=True)
    
    @pytest.mark.asyncio
    async def test_update_exercise(self):
        """Test updating an exercise."""
        mock_repo = Mock()
        mock_repo.update_exercise.return_value = {
            "id": "123",
            "user_id": "user-1",
            "name": "Updated Exercise",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-02T00:00:00"
        }
        
        service = ExerciseService()
        service.repository = mock_repo
        
        exercise_id = uuid4()
        user_id = uuid4()
        exercise_data = ExerciseUpdate(name="Updated Exercise")
        result = await service.update_exercise(exercise_id, user_id, exercise_data)
        
        assert result["name"] == "Updated Exercise"
        mock_repo.update_exercise.assert_called_once_with(exercise_id, user_id, "Updated Exercise")
    
    @pytest.mark.asyncio
    async def test_update_exercise_not_found(self):
        """Test update_exercise raises ExerciseNotFoundError when not found."""
        mock_repo = Mock()
        mock_repo.update_exercise.return_value = None
        
        service = ExerciseService()
        service.repository = mock_repo
        
        exercise_id = uuid4()
        user_id = uuid4()
        exercise_data = ExerciseUpdate(name="Updated Exercise")
        
        with pytest.raises(ExerciseNotFoundError):
            await service.update_exercise(exercise_id, user_id, exercise_data)
    
    @pytest.mark.asyncio
    async def test_delete_exercise(self):
        """Test deleting an exercise."""
        mock_repo = Mock()
        mock_repo.delete_exercise.return_value = True
        
        service = ExerciseService()
        service.repository = mock_repo
        
        exercise_id = uuid4()
        user_id = uuid4()
        await service.delete_exercise(exercise_id, user_id)
        
        mock_repo.delete_exercise.assert_called_once_with(exercise_id, user_id)
    
    @pytest.mark.asyncio
    async def test_delete_exercise_not_found(self):
        """Test delete_exercise raises ExerciseNotFoundError when not found."""
        mock_repo = Mock()
        mock_repo.delete_exercise.return_value = False
        
        service = ExerciseService()
        service.repository = mock_repo
        
        exercise_id = uuid4()
        user_id = uuid4()
        
        with pytest.raises(ExerciseNotFoundError):
            await service.delete_exercise(exercise_id, user_id)
    
    @pytest.mark.asyncio
    async def test_search_exercises(self):
        """Test searching exercises."""
        mock_repo = Mock()
        mock_repo.search_exercises.return_value = [
            {"id": "1", "name": "Bench Press"},
            {"id": "2", "name": "Incline Bench Press"}
        ]
        
        service = ExerciseService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.search_exercises(user_id, "bench")
        
        assert len(result) == 2
        mock_repo.search_exercises.assert_called_once_with(user_id, "bench", sort_alphabetically=True)
    
    @pytest.mark.asyncio
    async def test_search_exercises_empty_query_returns_all(self):
        """Test search with empty query returns all exercises."""
        mock_repo = Mock()
        mock_repo.get_all_exercises.return_value = [
            {"id": "1", "name": "Bench Press"},
            {"id": "2", "name": "Squat"}
        ]
        
        service = ExerciseService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.search_exercises(user_id, "")
        
        assert len(result) == 2
        mock_repo.get_all_exercises.assert_called_once_with(user_id, sort_alphabetically=True)
    
    @pytest.mark.asyncio
    async def test_search_exercises_whitespace_query_returns_all(self):
        """Test search with whitespace-only query returns all exercises."""
        mock_repo = Mock()
        mock_repo.get_all_exercises.return_value = [
            {"id": "1", "name": "Deadlift"}
        ]
        
        service = ExerciseService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.search_exercises(user_id, "   ")
        
        assert len(result) == 1
        mock_repo.get_all_exercises.assert_called_once_with(user_id, sort_alphabetically=True)
