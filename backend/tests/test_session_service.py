"""
Tests for SessionService.
"""
import pytest
from uuid import uuid4
from datetime import datetime, timezone
from unittest.mock import Mock, MagicMock
from app.services.session_service import (
    SessionService, 
    SessionNotFoundError, 
    ActiveSessionExistsError,
    SessionNotActiveError
)
from app.models.schemas import SessionExerciseEdit, WorkoutSessionCreate, WorkoutSessionUpdate, SessionStatus
from app.services.set_service import SessionExerciseNotFoundError


class TestSessionService:
    """Test suite for SessionService class."""
    
    @pytest.mark.asyncio
    async def test_create_session_from_template(self):
        """Test creating a session from a template."""
        user_id = uuid4()
        template_id = uuid4()
        session_id = uuid4()
        
        # Mock repositories
        mock_session_repo = Mock()
        mock_template_repo = Mock()
        mock_client = Mock()
        
        # Setup mocks
        mock_session_repo.has_active_session.return_value = False
        mock_template_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "name": "Push Day",
            "exercises": [
                {"exercise_id": "ex-1", "order_index": 0},
                {"exercise_id": "ex-2", "order_index": 1}
            ]
        }
        mock_session_repo.create_session.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "template_id": str(template_id),
            "status": "active",
            "started_at": datetime.now(timezone.utc).isoformat()
        }
        
        # Mock the client table insert
        mock_table = Mock()
        mock_table.insert.return_value.execute.return_value.data = [
            {"id": "se-1", "session_id": str(session_id), "exercise_id": "ex-1", "order_index": 0},
            {"id": "se-2", "session_id": str(session_id), "exercise_id": "ex-2", "order_index": 1}
        ]
        mock_session_repo.client.table.return_value = mock_table
        
        mock_session_repo.get_active_session_with_exercises.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "template_id": str(template_id),
            "status": "active",
            "exercises": [
                {"id": "se-1", "exercise_id": "ex-1", "order_index": 0},
                {"id": "se-2", "exercise_id": "ex-2", "order_index": 1}
            ]
        }
        
        mock_session_repo.get_last_sets.return_value = {
            "ex-1": [{"set_number": 1, "weight": 80, "reps": 8}]
        }
        
        # Create service and inject mocks
        service = SessionService()
        service.session_repository = mock_session_repo
        service.template_repository = mock_template_repo
        
        # Test
        session_data = WorkoutSessionCreate(template_id=template_id)
        result = await service.create_session_from_template(user_id, session_data)
        
        assert result["status"] == "active"
        assert len(result["exercises"]) == 2
        assert result["exercises"][0]["last_sets"] == [{"set_number": 1, "weight": 80, "reps": 8}]
        mock_session_repo.has_active_session.assert_called_once_with(user_id)
        mock_session_repo.create_session.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_session_with_active_session_fails(self):
        """Test that creating a session fails when an active session exists."""
        user_id = uuid4()
        template_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.has_active_session.return_value = True
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        session_data = WorkoutSessionCreate(template_id=template_id)
        
        with pytest.raises(ActiveSessionExistsError):
            await service.create_session_from_template(user_id, session_data)
    
    @pytest.mark.asyncio
    async def test_get_session(self):
        """Test retrieving a session by ID."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.get_session_with_exercises.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "active",
            "exercises": []
        }
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        result = await service.get_session(session_id, user_id)
        
        assert result["id"] == str(session_id)
        assert result["status"] == "active"
        mock_session_repo.get_session_with_exercises.assert_called_once_with(session_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_session_not_found(self):
        """Test retrieving a non-existent session raises error."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.get_session_with_exercises.return_value = None
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        with pytest.raises(SessionNotFoundError):
            await service.get_session(session_id, user_id)
    
    @pytest.mark.asyncio
    async def test_complete_session(self):
        """Test completing an active session."""
        user_id = uuid4()
        session_id = uuid4()
        started_at = datetime.now(timezone.utc)
        
        mock_session_repo = Mock()
        mock_session_repo.get_session_by_id.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "active",
            "started_at": started_at.isoformat()
        }
        mock_session_repo.complete_session.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "completed",
            "started_at": started_at.isoformat(),
            "completed_at": datetime.now(timezone.utc).isoformat()
        }
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        result = await service.complete_session(session_id, user_id)
        
        assert result["status"] == "completed"
        assert "duration_seconds" in result
        mock_session_repo.complete_session.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_complete_non_active_session_fails(self):
        """Test that completing a non-active session fails."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.get_session_by_id.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "completed"
        }
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        with pytest.raises(SessionNotActiveError):
            await service.complete_session(session_id, user_id)
    
    @pytest.mark.asyncio
    async def test_cancel_session(self):
        """Test cancelling an active session."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.get_session_by_id.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "active"
        }
        mock_session_repo.cancel_session.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "cancelled"
        }
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        result = await service.cancel_session(session_id, user_id)
        
        assert result["status"] == "cancelled"
        mock_session_repo.cancel_session.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_cancel_non_active_session_fails(self):
        """Test that cancelling a non-active session fails."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.get_session_by_id.return_value = {
            "id": str(session_id),
            "user_id": str(user_id),
            "status": "completed"
        }
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        with pytest.raises(SessionNotActiveError):
            await service.cancel_session(session_id, user_id)
    
    @pytest.mark.asyncio
    async def test_delete_session(self):
        """Test deleting a session."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.delete_session.return_value = True
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        await service.delete_session(session_id, user_id)
        
        mock_session_repo.delete_session.assert_called_once_with(session_id, user_id)
    
    @pytest.mark.asyncio
    async def test_delete_session_not_found(self):
        """Test deleting a non-existent session raises error."""
        user_id = uuid4()
        session_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.delete_session.return_value = False
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        with pytest.raises(SessionNotFoundError):
            await service.delete_session(session_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_active_session(self):
        """Test that the active session comes with the last sets of each exercise."""
        user_id = uuid4()
        last_sets = [{"set_number": 1, "weight": 80, "reps": 8}]
        
        mock_session_repo = Mock()
        mock_session_repo.get_active_session_with_exercises.return_value = {
            "status": "active",
            "exercises": [{"exercise_id": "ex-1"}, {"exercise_id": "ex-2"}]
        }
        mock_session_repo.get_last_sets.return_value = {"ex-1": last_sets}
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        result = await service.get_active_session(user_id)
        
        assert [e["last_sets"] for e in result["exercises"]] == [last_sets, []]
        mock_session_repo.get_last_sets.assert_called_once_with(user_id, ["ex-1", "ex-2"])
    
    @pytest.mark.asyncio
    async def test_get_active_session_without_last_sets(self):
        """Test that the session is still returned when the last sets fail to load."""
        mock_session_repo = Mock()
        mock_session_repo.get_active_session_with_exercises.return_value = {
            "status": "active",
            "exercises": [{"exercise_id": "ex-1"}]
        }
        mock_session_repo.get_last_sets.side_effect = Exception("Connection lost")
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        result = await service.get_active_session(uuid4())
        
        # A missing key, not an empty list, which would mean there were no sets last time
        assert result["exercises"] == [{"exercise_id": "ex-1"}]
    
    @pytest.mark.asyncio
    async def test_get_active_session_database_error(self):
        """Test that a database error is not reported as no active session."""
        mock_session_repo = Mock()
        mock_session_repo.get_active_session_with_exercises.side_effect = Exception("Connection lost")
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        with pytest.raises(Exception, match="Connection lost"):
            await service.get_active_session(uuid4())
    
    @pytest.mark.asyncio
    async def test_get_active_session_none(self):
        """Test retrieving active session when none exists."""
        user_id = uuid4()
        
        mock_session_repo = Mock()
        mock_session_repo.get_active_session_with_exercises.return_value = None
        
        service = SessionService()
        service.session_repository = mock_session_repo
        
        result = await service.get_active_session(user_id)
        
        assert result is None
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("sent, stored", [("  Slept badly\n", "Slept badly"), ("", None), ("  ", None)])
    async def test_update_session_note(self, sent, stored):
        """Test that a workout note is saved and that an empty one is removed."""
        user_id, session_id = uuid4(), uuid4()
        service = SessionService()
        service.session_repository = Mock()
        
        await service.update_session(session_id, user_id, WorkoutSessionUpdate(notes=sent))
        
        service.session_repository.update.assert_called_once_with(session_id, {"notes": stored}, user_id)
        service.session_repository.update_session_status.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_update_session_without_note_keeps_it(self):
        """Test that a status change does not touch the note."""
        service = SessionService()
        service.session_repository = Mock()
        
        await service.update_session(uuid4(), uuid4(), WorkoutSessionUpdate(status=SessionStatus.COMPLETED))
        
        service.session_repository.update.assert_not_called()
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("sent, stored", [("Seat 4", "Seat 4"), ("", None)])
    async def test_update_session_exercise_note(self, sent, stored):
        """Test that an exercise note is saved and that an empty one is removed."""
        session_id, session_exercise_id = uuid4(), uuid4()
        service = SessionService()
        service.session_repository = Mock()
        
        await service.update_session_exercise(
            session_id, session_exercise_id, uuid4(), SessionExerciseEdit(notes=sent)
        )
        
        service.session_repository.update_session_exercise.assert_called_once_with(
            session_id, session_exercise_id, {"notes": stored}
        )
    
    @pytest.mark.asyncio
    async def test_update_exercise_in_session_of_another_user(self):
        """Test that nothing is written when the session is not the user's."""
        service = SessionService()
        service.session_repository = Mock()
        service.session_repository.session_exists.return_value = False
        
        with pytest.raises(SessionNotFoundError):
            await service.update_session_exercise(uuid4(), uuid4(), uuid4(), SessionExerciseEdit(notes="x"))
        
        service.session_repository.update_session_exercise.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_update_exercise_from_another_session(self):
        """Test that an exercise that is not in the session is reported as not found."""
        service = SessionService()
        service.session_repository = Mock()
        service.session_repository.update_session_exercise.return_value = None
        
        with pytest.raises(SessionExerciseNotFoundError):
            await service.update_session_exercise(uuid4(), uuid4(), uuid4(), SessionExerciseEdit(notes="x"))
