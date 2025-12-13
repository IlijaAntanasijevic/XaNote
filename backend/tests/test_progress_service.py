"""
Tests for ProgressService.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from uuid import uuid4
from datetime import datetime, timezone
from decimal import Decimal

from app.services.progress_service import ProgressService


class TestProgressService:
    """Test suite for ProgressService."""
    
    @pytest.fixture
    def mock_client(self):
        """Create a mock Supabase client."""
        return Mock()
    
    @pytest.fixture
    def progress_service(self, mock_client):
        """Create a ProgressService instance with mock client."""
        return ProgressService(client=mock_client)
    
    @pytest.fixture
    def user_id(self):
        """Generate a test user ID."""
        return uuid4()
    
    @pytest.fixture
    def exercise_id(self):
        """Generate a test exercise ID."""
        return uuid4()
    
    @pytest.fixture
    def session_id(self):
        """Generate a test session ID."""
        return uuid4()
    
    @pytest.mark.asyncio
    async def test_get_session_history(self, progress_service, user_id, mock_client):
        """Test retrieving session history in reverse chronological order."""
        # Mock completed sessions
        mock_sessions = [
            {
                "id": str(uuid4()),
                "user_id": str(user_id),
                "template_id": str(uuid4()),
                "started_at": "2024-01-03T10:00:00Z",
                "completed_at": "2024-01-03T11:00:00Z",
                "status": "completed"
            },
            {
                "id": str(uuid4()),
                "user_id": str(user_id),
                "template_id": str(uuid4()),
                "started_at": "2024-01-02T10:00:00Z",
                "completed_at": "2024-01-02T11:00:00Z",
                "status": "completed"
            }
        ]
        
        # Mock repository method
        progress_service.session_repository.get_completed_sessions = Mock(
            return_value=mock_sessions
        )
        
        # Mock template queries
        mock_table = Mock()
        mock_client.table.return_value = mock_table
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.single.return_value = mock_table
        mock_table.execute.return_value = Mock(data={"name": "Test Template", "training_day": "Push"})
        
        # Call the method
        result = await progress_service.get_session_history(user_id)
        
        # Verify
        assert len(result) == 2
        assert result[0]["started_at"] == "2024-01-03T10:00:00Z"
        assert result[1]["started_at"] == "2024-01-02T10:00:00Z"
        progress_service.session_repository.get_completed_sessions.assert_called_once_with(
            user_id, 
            order_by_recent=True
        )
    
    @pytest.mark.asyncio
    async def test_get_session_history_with_limit(self, progress_service, user_id):
        """Test retrieving session history with a limit."""
        # Mock completed sessions
        mock_sessions = [
            {"id": str(uuid4()), "started_at": f"2024-01-{i:02d}T10:00:00Z"}
            for i in range(10, 0, -1)
        ]
        
        progress_service.session_repository.get_completed_sessions = Mock(
            return_value=mock_sessions
        )
        
        # Call with limit
        result = await progress_service.get_session_history(user_id, limit=5)
        
        # Verify only 5 sessions returned
        assert len(result) == 5
    
    @pytest.mark.asyncio
    async def test_get_session_detail(self, progress_service, session_id, user_id):
        """Test retrieving detailed session information."""
        # Mock session with exercises
        mock_session = {
            "id": str(session_id),
            "user_id": str(user_id),
            "started_at": "2024-01-01T10:00:00Z",
            "completed_at": "2024-01-01T11:00:00Z",
            "status": "completed",
            "exercises": [
                {
                    "id": str(uuid4()),
                    "exercise_id": str(uuid4()),
                    "exercises": {"name": "Bench Press"},
                    "exercise_sets": [
                        {"set_number": 2, "weight": "100.0", "reps": 10},
                        {"set_number": 1, "weight": "100.0", "reps": 10}
                    ]
                }
            ]
        }
        
        progress_service.session_repository.get_session_with_exercises = Mock(
            return_value=mock_session
        )
        
        # Call the method
        result = await progress_service.get_session_detail(session_id, user_id)
        
        # Verify
        assert result is not None
        assert result["id"] == str(session_id)
        assert len(result["exercises"]) == 1
        # Verify sets are ordered by set_number
        sets = result["exercises"][0]["exercise_sets"]
        assert sets[0]["set_number"] == 1
        assert sets[1]["set_number"] == 2
    
    @pytest.mark.asyncio
    async def test_get_session_detail_not_found(self, progress_service, session_id, user_id):
        """Test retrieving session detail when session doesn't exist."""
        progress_service.session_repository.get_session_with_exercises = Mock(
            return_value=None
        )
        
        result = await progress_service.get_session_detail(session_id, user_id)
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_get_sessions_by_exercise(self, progress_service, user_id, exercise_id, mock_client):
        """Test filtering sessions by exercise."""
        # Mock completed sessions - now using optimized JOIN query
        session1_id = uuid4()
        template_id = uuid4()
        
        # Mock the optimized workout_sessions query response with JOIN
        mock_sessions_response = Mock()
        mock_sessions_response.data = [
            {
                "id": str(session1_id),
                "template_id": str(template_id),
                "started_at": "2024-01-02T10:00:00Z",
                "completed_at": "2024-01-02T11:00:00Z",
                "status": "completed",
                "workout_templates": {"name": "Test Template"}
            }
        ]
        
        # Setup mock chain for the optimized single query
        mock_table = Mock()
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.in_.return_value = mock_table
        mock_table.order.return_value = mock_table
        mock_table.execute.return_value = mock_sessions_response
        
        mock_client.table.return_value = mock_table
        
        # Call the method
        result = await progress_service.get_sessions_by_exercise(user_id, exercise_id)
        
        # Verify session1 is returned with flattened template data
        assert len(result) == 1
        assert result[0]["id"] == str(session1_id)
        assert result[0]["template_name"] == "Test Template"
        assert "workout_templates" not in result[0]  # Should be flattened
    
    @pytest.mark.asyncio
    async def test_get_exercise_progression_data(self, progress_service, user_id, exercise_id, mock_client):
        """Test retrieving exercise progression data."""
        # Mock exercise
        mock_exercise = {
            "id": str(exercise_id),
            "name": "Bench Press",
            "user_id": str(user_id)
        }
        
        progress_service.exercise_repository.get_exercise_by_id = Mock(
            return_value=mock_exercise
        )
        
        # Mock completed sessions
        session_id = uuid4()
        mock_sessions = [
            {
                "id": str(session_id),
                "started_at": "2024-01-01T10:00:00Z",
                "completed_at": "2024-01-01T11:00:00Z"
            }
        ]
        
        progress_service.session_repository.get_completed_sessions = Mock(
            return_value=mock_sessions
        )
        
        # Mock session_exercises and sets queries
        session_exercise_id = uuid4()
        mock_table = Mock()
        mock_client.table.return_value = mock_table
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.in_.return_value = mock_table
        mock_table.order.return_value = mock_table
        
        # Mock responses - now using batch queries
        mock_table.execute.side_effect = [
            Mock(data=[{"id": str(session_exercise_id), "session_id": str(session_id)}]),  # session_exercises batch query
            Mock(data=[  # sets batch query
                {"session_exercise_id": str(session_exercise_id), "set_number": 1, "weight": "100.0", "reps": 10},
                {"session_exercise_id": str(session_exercise_id), "set_number": 2, "weight": "100.0", "reps": 10}
            ])
        ]
        
        # Call the method
        result = await progress_service.get_exercise_progression_data(user_id, exercise_id)
        
        # Verify
        assert result["exercise"] == mock_exercise
        assert len(result["progression"]) == 1
        assert result["progression"][0]["session_id"] == str(session_id)
        assert len(result["progression"][0]["sets"]) == 2
    
    @pytest.mark.asyncio
    async def test_get_exercise_progression_data_exercise_not_found(
        self, progress_service, user_id, exercise_id
    ):
        """Test progression data when exercise doesn't exist."""
        progress_service.exercise_repository.get_exercise_by_id = Mock(
            return_value=None
        )
        
        result = await progress_service.get_exercise_progression_data(user_id, exercise_id)
        
        assert result["exercise"] is None
        assert result["progression"] == []
    
    @pytest.mark.asyncio
    async def test_get_progress_summary(self, progress_service, user_id, mock_client):
        """Test retrieving progress summary."""
        # Mock counts
        progress_service.session_repository.count_sessions = Mock(return_value=10)
        
        # Mock optimized exercises count query
        mock_exercises_count_response = Mock()
        mock_exercises_count_response.count = 5
        
        # Mock recent sessions
        mock_recent = [
            {"id": str(uuid4()), "started_at": "2024-01-01T10:00:00Z"}
        ]
        progress_service.session_repository.get_completed_sessions = Mock(
            return_value=mock_recent
        )
        
        # Mock session_exercises query for frequency
        mock_table = Mock()
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.in_.return_value = mock_table
        
        exercise_id = uuid4()
        
        # Setup mock to handle both exercises count query and session_exercises query
        def mock_table_side_effect(table_name):
            if table_name == "exercises":
                exercises_table = Mock()
                exercises_table.select.return_value = exercises_table
                exercises_table.eq.return_value = exercises_table
                exercises_table.execute.return_value = mock_exercises_count_response
                return exercises_table
            else:  # session_exercises table
                se_table = Mock()
                se_table.select.return_value = se_table
                se_table.in_.return_value = se_table
                se_table.execute.return_value = Mock(data=[
                    {"exercise_id": str(exercise_id), "exercises": {"name": "Bench Press"}},
                    {"exercise_id": str(exercise_id), "exercises": {"name": "Bench Press"}},
                ])
                return se_table
        
        mock_client.table.side_effect = mock_table_side_effect
        
        # Call the method
        result = await progress_service.get_progress_summary(user_id)
        
        # Verify
        assert result["total_sessions"] == 10
        assert result["total_exercises"] == 5
        assert len(result["recent_sessions"]) == 1
        assert len(result["most_frequent_exercises"]) == 1
        assert result["most_frequent_exercises"][0]["count"] == 2
