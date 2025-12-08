"""
Tests for SetService.
"""
import pytest
from decimal import Decimal
from uuid import uuid4
from unittest.mock import Mock, MagicMock, patch

from app.services.set_service import (
    SetService,
    SetNotFoundError,
    SessionExerciseNotFoundError
)


class TestSetService:
    """Test cases for SetService."""
    
    @pytest.fixture
    def mock_set_repository(self):
        """Create a mock SetRepository."""
        return Mock()
    
    @pytest.fixture
    def mock_session_repository(self):
        """Create a mock SessionRepository."""
        return Mock()
    
    @pytest.fixture
    def set_service(self, mock_set_repository, mock_session_repository):
        """Create a SetService with mocked dependencies."""
        with patch('app.services.set_service.SetRepository', return_value=mock_set_repository), \
             patch('app.services.set_service.SessionRepository', return_value=mock_session_repository):
            service = SetService()
            service.set_repository = mock_set_repository
            service.session_repository = mock_session_repository
            service.client = Mock()
            return service
    
    @pytest.mark.asyncio
    async def test_create_set_with_values(self, set_service, mock_set_repository):
        """Test creating a set with explicit weight and reps."""
        session_exercise_id = uuid4()
        weight = Decimal("100.5")
        reps = 10
        
        # Mock session exercise exists check
        set_service.client.table = Mock(return_value=Mock(
            select=Mock(return_value=Mock(
                eq=Mock(return_value=Mock(
                    execute=Mock(return_value=Mock(data=[{"id": str(session_exercise_id)}]))
                ))
            ))
        ))
        
        mock_set_repository.get_next_set_number.return_value = 1
        mock_set_repository.create_set.return_value = {
            "id": str(uuid4()),
            "session_exercise_id": str(session_exercise_id),
            "set_number": 1,
            "weight": float(weight),
            "reps": reps
        }
        
        result = await set_service.create_set(
            session_exercise_id=session_exercise_id,
            weight=weight,
            reps=reps
        )
        
        assert result["weight"] == float(weight)
        assert result["reps"] == reps
        mock_set_repository.create_set.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_set_with_defaults_from_previous(self, set_service, mock_set_repository):
        """Test creating a set with defaults from previous set."""
        session_exercise_id = uuid4()
        
        # Mock session exercise exists check
        set_service.client.table = Mock(return_value=Mock(
            select=Mock(return_value=Mock(
                eq=Mock(return_value=Mock(
                    execute=Mock(return_value=Mock(data=[{"id": str(session_exercise_id)}]))
                ))
            ))
        ))
        
        # Mock previous set
        mock_set_repository.get_latest_set.return_value = {
            "weight": 50.0,
            "reps": 8
        }
        mock_set_repository.get_next_set_number.return_value = 2
        mock_set_repository.create_set.return_value = {
            "id": str(uuid4()),
            "session_exercise_id": str(session_exercise_id),
            "set_number": 2,
            "weight": 50.0,
            "reps": 8
        }
        
        result = await set_service.create_set(
            session_exercise_id=session_exercise_id
        )
        
        assert result["weight"] == 50.0
        assert result["reps"] == 8
        mock_set_repository.get_latest_set.assert_called_once_with(session_exercise_id)
    
    @pytest.mark.asyncio
    async def test_create_set_no_previous_uses_defaults(self, set_service, mock_set_repository):
        """Test creating a set with no previous set uses default values."""
        session_exercise_id = uuid4()
        
        # Mock session exercise exists check
        set_service.client.table = Mock(return_value=Mock(
            select=Mock(return_value=Mock(
                eq=Mock(return_value=Mock(
                    execute=Mock(return_value=Mock(data=[{"id": str(session_exercise_id)}]))
                ))
            ))
        ))
        
        # Mock no previous set
        mock_set_repository.get_latest_set.return_value = None
        mock_set_repository.get_next_set_number.return_value = 1
        mock_set_repository.create_set.return_value = {
            "id": str(uuid4()),
            "session_exercise_id": str(session_exercise_id),
            "set_number": 1,
            "weight": 0.0,
            "reps": 0
        }
        
        result = await set_service.create_set(
            session_exercise_id=session_exercise_id
        )
        
        assert result["weight"] == 0.0
        assert result["reps"] == 0
    
    @pytest.mark.asyncio
    async def test_create_set_session_exercise_not_found(self, set_service):
        """Test creating a set for non-existent session exercise raises error."""
        session_exercise_id = uuid4()
        
        # Mock session exercise does not exist
        set_service.client.table = Mock(return_value=Mock(
            select=Mock(return_value=Mock(
                eq=Mock(return_value=Mock(
                    execute=Mock(return_value=Mock(data=[]))
                ))
            ))
        ))
        
        with pytest.raises(SessionExerciseNotFoundError):
            await set_service.create_set(session_exercise_id=session_exercise_id)
    
    @pytest.mark.asyncio
    async def test_get_set(self, set_service, mock_set_repository):
        """Test getting a set by ID."""
        set_id = uuid4()
        mock_set_repository.get_set_by_id.return_value = {
            "id": str(set_id),
            "weight": 100.0,
            "reps": 10
        }
        
        result = await set_service.get_set(set_id)
        
        assert result["id"] == str(set_id)
        mock_set_repository.get_set_by_id.assert_called_once_with(set_id)
    
    @pytest.mark.asyncio
    async def test_get_set_not_found(self, set_service, mock_set_repository):
        """Test getting a non-existent set raises error."""
        set_id = uuid4()
        mock_set_repository.get_set_by_id.return_value = None
        
        with pytest.raises(SetNotFoundError):
            await set_service.get_set(set_id)
    
    @pytest.mark.asyncio
    async def test_get_sets_for_session_exercise(self, set_service, mock_set_repository):
        """Test getting all sets for a session exercise."""
        session_exercise_id = uuid4()
        mock_sets = [
            {"id": str(uuid4()), "set_number": 1, "weight": 100.0, "reps": 10},
            {"id": str(uuid4()), "set_number": 2, "weight": 100.0, "reps": 9}
        ]
        mock_set_repository.get_sets_by_session_exercise.return_value = mock_sets
        
        result = await set_service.get_sets_for_session_exercise(session_exercise_id)
        
        assert len(result) == 2
        assert result[0]["set_number"] == 1
        mock_set_repository.get_sets_by_session_exercise.assert_called_once_with(
            session_exercise_id,
            order_by_set_number=True
        )
    
    @pytest.mark.asyncio
    async def test_update_set(self, set_service, mock_set_repository):
        """Test updating a set."""
        set_id = uuid4()
        new_weight = Decimal("110.0")
        new_reps = 12
        
        mock_set_repository.get_set_by_id.return_value = {
            "id": str(set_id),
            "weight": 100.0,
            "reps": 10
        }
        mock_set_repository.update_set.return_value = {
            "id": str(set_id),
            "weight": float(new_weight),
            "reps": new_reps
        }
        
        result = await set_service.update_set(
            set_id=set_id,
            weight=new_weight,
            reps=new_reps
        )
        
        assert result["weight"] == float(new_weight)
        assert result["reps"] == new_reps
        mock_set_repository.update_set.assert_called_once_with(
            set_id=set_id,
            weight=new_weight,
            reps=new_reps
        )
    
    @pytest.mark.asyncio
    async def test_update_set_not_found(self, set_service, mock_set_repository):
        """Test updating a non-existent set raises error."""
        set_id = uuid4()
        mock_set_repository.get_set_by_id.return_value = None
        
        with pytest.raises(SetNotFoundError):
            await set_service.update_set(set_id=set_id, weight=Decimal("100.0"))
    
    @pytest.mark.asyncio
    async def test_delete_set(self, set_service, mock_set_repository):
        """Test deleting a set."""
        set_id = uuid4()
        
        mock_set_repository.get_set_by_id.return_value = {
            "id": str(set_id)
        }
        mock_set_repository.delete_set.return_value = True
        
        await set_service.delete_set(set_id)
        
        mock_set_repository.delete_set.assert_called_once_with(set_id)
    
    @pytest.mark.asyncio
    async def test_delete_set_not_found(self, set_service, mock_set_repository):
        """Test deleting a non-existent set raises error."""
        set_id = uuid4()
        mock_set_repository.get_set_by_id.return_value = None
        
        with pytest.raises(SetNotFoundError):
            await set_service.delete_set(set_id)
    
    @pytest.mark.asyncio
    async def test_reorder_sets(self, set_service, mock_set_repository):
        """Test reordering sets."""
        session_exercise_id = uuid4()
        set_ids = [uuid4(), uuid4(), uuid4()]
        
        # Mock session exercise exists check
        set_service.client.table = Mock(return_value=Mock(
            select=Mock(return_value=Mock(
                eq=Mock(return_value=Mock(
                    execute=Mock(return_value=Mock(data=[{"id": str(session_exercise_id)}]))
                ))
            ))
        ))
        
        mock_reordered_sets = [
            {"id": str(set_ids[0]), "set_number": 1},
            {"id": str(set_ids[1]), "set_number": 2},
            {"id": str(set_ids[2]), "set_number": 3}
        ]
        mock_set_repository.reorder_sets.return_value = mock_reordered_sets
        
        result = await set_service.reorder_sets(
            session_exercise_id=session_exercise_id,
            set_id_order=set_ids
        )
        
        assert len(result) == 3
        mock_set_repository.reorder_sets.assert_called_once_with(
            session_exercise_id=session_exercise_id,
            set_id_order=set_ids
        )
    
    @pytest.mark.asyncio
    async def test_reorder_sets_session_exercise_not_found(self, set_service):
        """Test reordering sets for non-existent session exercise raises error."""
        session_exercise_id = uuid4()
        set_ids = [uuid4(), uuid4()]
        
        # Mock session exercise does not exist
        set_service.client.table = Mock(return_value=Mock(
            select=Mock(return_value=Mock(
                eq=Mock(return_value=Mock(
                    execute=Mock(return_value=Mock(data=[]))
                ))
            ))
        ))
        
        with pytest.raises(SessionExerciseNotFoundError):
            await set_service.reorder_sets(
                session_exercise_id=session_exercise_id,
                set_id_order=set_ids
            )
