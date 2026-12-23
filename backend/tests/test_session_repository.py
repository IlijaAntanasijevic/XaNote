"""
Tests for the SessionRepository.
"""
import pytest
from datetime import datetime
from uuid import uuid4
from unittest.mock import Mock
from httpx import Request, Response
from postgrest import SyncPostgrestClient
from app.repositories.session_repository import SessionRepository


class TestSessionRepository:
    """Test suite for SessionRepository class."""
    
    def test_repository_initialization(self):
        """Test that SessionRepository initializes with correct table name."""
        repo = SessionRepository()
        assert repo.table_name == "workout_sessions"
    
    def test_repository_with_custom_client(self):
        """Test that repository can use a custom client."""
        mock_client = Mock()
        repo = SessionRepository(client=mock_client)
        assert repo._client == mock_client
    
    def test_create_session(self):
        """Test creating a workout session."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "session-123",
            "user_id": "user-1",
            "template_id": "template-1",
            "started_at": "2024-01-01T10:00:00",
            "status": "active",
            "completed_at": None,
            "created_at": "2024-01-01T10:00:00",
            "updated_at": "2024-01-01T10:00:00"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        template_id = uuid4()
        result = repo.create_session(user_id, template_id)
        
        assert result["status"] == "active"
        assert result["user_id"] == "user-1"
        assert result["template_id"] == "template-1"
        mock_client.table.assert_called_with("workout_sessions")

    def test_create_session_with_custom_start_time(self):
        """Test creating a session with a custom start time."""
        mock_client = Mock()
        mock_response = Mock()
        custom_time = datetime(2024, 1, 15, 14, 30, 0)
        mock_response.data = [{
            "id": "session-123",
            "started_at": custom_time.isoformat(),
            "status": "active"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        template_id = uuid4()
        result = repo.create_session(user_id, template_id, started_at=custom_time)
        
        # Verify that the insert was called with the custom time
        insert_call = mock_client.table.return_value.insert.call_args
        assert custom_time.isoformat() in insert_call[0][0]["started_at"]
    
    def test_get_session_by_id(self):
        """Test retrieving a session by ID."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "session-123",
            "user_id": "user-1",
            "status": "active"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.get_session_by_id(session_id, user_id)
        
        assert result is not None
        assert result["status"] == "active"
    
    def test_get_session_by_id_not_found(self):
        """Test get_session_by_id returns None when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.get_session_by_id(session_id, user_id)
        
        assert result is None

    def test_get_all_sessions(self):
        """Test retrieving all sessions for a user."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "status": "completed"},
            {"id": "2", "status": "active"},
            {"id": "3", "status": "cancelled"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_all_sessions(user_id)
        
        assert len(result) == 3
    
    def test_get_sessions_by_status(self):
        """Test retrieving sessions filtered by status."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "status": "active"},
            {"id": "2", "status": "active"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_sessions_by_status(user_id, "active")
        
        assert len(result) == 2
        assert all(s["status"] == "active" for s in result)
    
    def test_get_active_session(self):
        """Test retrieving the active session for a user."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "active-session", "status": "active"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_active_session(user_id)
        
        assert result is not None
        assert result["status"] == "active"
    
    def test_get_active_session_none(self):
        """Test get_active_session returns None when no active session exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_active_session(user_id)
        
        assert result is None

    def test_has_active_session_true(self):
        """Test has_active_session returns True when active session exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "active-session", "status": "active"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.has_active_session(user_id)
        
        assert result is True
    
    def test_has_active_session_false(self):
        """Test has_active_session returns False when no active session exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.has_active_session(user_id)
        
        assert result is False
    
    def test_update_session_status(self):
        """Test updating a session's status."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "session-123",
            "status": "completed",
            "completed_at": "2024-01-01T12:00:00"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        completed_time = datetime(2024, 1, 1, 12, 0, 0)
        result = repo.update_session_status(session_id, user_id, "completed", completed_time)
        
        assert result is not None
        assert result["status"] == "completed"
    
    def test_complete_session(self):
        """Test marking a session as completed."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "session-123",
            "status": "completed"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.complete_session(session_id, user_id)
        
        assert result is not None
        assert result["status"] == "completed"

    def test_cancel_session(self):
        """Test marking a session as cancelled."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "session-123",
            "status": "cancelled"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.cancel_session(session_id, user_id)
        
        assert result is not None
        assert result["status"] == "cancelled"
    
    def test_delete_session(self):
        """Test deleting a session."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "session-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.delete_session(session_id, user_id)
        
        assert result is True
    
    def test_delete_session_not_found(self):
        """Test delete_session returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.delete_session(session_id, user_id)
        
        assert result is False
    
    def test_session_exists(self):
        """Test checking if a session exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "session-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.session_exists(session_id, user_id)
        
        assert result is True

    def test_session_not_exists(self):
        """Test session_exists returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.session_exists(session_id, user_id)
        
        assert result is False
    
    def test_count_sessions(self):
        """Test counting sessions for a user."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 5
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.count_sessions(user_id)
        
        assert result == 5
    
    def test_count_sessions_by_status(self):
        """Test counting sessions filtered by status."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 3
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.count_sessions(user_id, status="completed")
        
        assert result == 3
    
    def test_get_completed_sessions_ordered(self):
        """Test retrieving completed sessions in reverse chronological order."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "3", "status": "completed", "started_at": "2024-01-03T10:00:00"},
            {"id": "2", "status": "completed", "started_at": "2024-01-02T10:00:00"},
            {"id": "1", "status": "completed", "started_at": "2024-01-01T10:00:00"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value.order.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_completed_sessions(user_id, order_by_recent=True)
        
        assert len(result) == 3
        # Verify order method was called with desc=True
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value.order.assert_called_once_with("started_at", desc=True)

    def test_get_completed_sessions_unordered(self):
        """Test retrieving completed sessions without ordering."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "status": "completed"},
            {"id": "2", "status": "completed"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value.order.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_completed_sessions(user_id, order_by_recent=False)
        
        assert len(result) == 2
    
    def test_get_session_with_exercises(self):
        """Test retrieving a session with its exercises and sets."""
        mock_client = Mock()
        
        # Mock the nested select response with all data in one query
        mock_response = Mock()
        mock_response.data = {
            "id": "session-123",
            "user_id": "user-1",
            "status": "active",
            "template_id": "template-1",
            "workout_templates": {"name": "Test Template"},
            "session_exercises": [
                {
                    "id": "se-1",
                    "session_id": "session-123",
                    "exercise_id": "ex-1",
                    "order_index": 0,
                    "exercises": {"id": "ex-1", "name": "Bench Press"},
                    "exercise_sets": [
                        {"id": "set-1", "weight": 100, "reps": 10}
                    ]
                },
                {
                    "id": "se-2",
                    "session_id": "session-123",
                    "exercise_id": "ex-2",
                    "order_index": 1,
                    "exercises": {"id": "ex-2", "name": "Squat"},
                    "exercise_sets": []
                }
            ]
        }
        
        # Setup mock chain for the single nested query
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value.single.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.get_session_with_exercises(session_id, user_id)
        
        assert result is not None
        assert "exercises" in result
        assert len(result["exercises"]) == 2
        assert result["exercises"][0]["exercises"]["name"] == "Bench Press"
        assert result["template_name"] == "Test Template"
    
    def test_get_session_with_exercises_not_found(self):
        """Test get_session_with_exercises returns None when session not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = None
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value.single.return_value = mock_query
        
        repo = SessionRepository(client=mock_client)
        session_id = uuid4()
        user_id = uuid4()
        result = repo.get_session_with_exercises(session_id, user_id)
        
        assert result is None
    
    def test_get_active_session_with_exercises(self):
        """Test that the active session is loaded with ordered exercises in one query."""
        repo, session = self._repo_with_rows([{
            "id": "session-123",
            "workout_templates": {
                "name": "Push Day", 
                "template_exercises": [
                    {"exercise_id": "ex-2", "order_index": 1},
                    {"exercise_id": "ex-1", "order_index": 0}
                ]
            },
            "session_exercises": [
                {"id": "se-2", "order_index": 1},
                {"id": "se-1", "order_index": 0}
            ]
        }])
        
        result = repo.get_active_session_with_exercises(uuid4())
        
        assert result["template_name"] == "Push Day"
        assert result["template_exercise_ids"] == ["ex-1", "ex-2"]
        assert [e["id"] for e in result["exercises"]] == ["se-1", "se-2"]
        session.request.assert_called_once()
        # Rest time continues from the newest set after a reload
        assert "session_exercise_id, created_at)" in session.request.call_args.kwargs["params"]["select"]
    
    def test_get_active_session_with_exercises_none(self):
        """Test that None is returned when there is no active session."""
        repo, _ = self._repo_with_rows([])
        
        assert repo.get_active_session_with_exercises(uuid4()) is None
    
    def test_get_active_session_with_exercises_raises_database_errors(self):
        """Test that a failed query is not reported as no active session."""
        repo, session = self._repo_with_rows([])
        session.request.side_effect = ConnectionError("Connection lost")
        
        with pytest.raises(ConnectionError):
            repo.get_active_session_with_exercises(uuid4())
    
    def test_get_last_sets(self):
        """Test that last sets come from the newest completed session of each exercise."""
        repo, session = self._repo_with_rows([
            {"id": "ex-1", "session_exercises": [{
                "exercise_sets": [
                    {"set_number": 2, "weight": 80, "reps": 7},
                    {"set_number": 1, "weight": 80, "reps": 8}
                ]
            }]},
            {"id": "ex-2", "session_exercises": []}
        ])
        user_id = uuid4()
        
        result = repo.get_last_sets(user_id, ["ex-1", "ex-2"])
        
        assert result == {"ex-1": [
            {"set_number": 1, "weight": 80, "reps": 8},
            {"set_number": 2, "weight": 80, "reps": 7}
        ]}
        
        # The database picks the session, so check what it is asked for
        params = session.request.call_args.kwargs["params"]
        assert params["id"] == "in.(ex-1,ex-2)"
        assert "exercise_sets!inner" in params["select"]  # Skips sessions where it has no sets
        assert params["session_exercises.workout_sessions.user_id"] == f"eq.{user_id}"
        assert params["session_exercises.workout_sessions.status"] == "eq.completed"
        assert params["session_exercises.order"] == "workout_sessions(started_at).desc"
        assert params["session_exercises.limit"] == "1"
        assert not any("template" in value for value in params.values())
    
    def test_get_last_notes(self):
        """Test that notes come from the newest completed session of the template."""
        row = {"notes": "Slept badly", "session_exercises": [{"exercise_id": "ex-1", "notes": "Seat 4"}]}
        repo, session = self._repo_with_rows([row])
        user_id = uuid4()
        
        assert repo.get_last_notes(user_id, "template-1") == row
        
        params = session.request.call_args.kwargs["params"]
        assert params["user_id"] == f"eq.{user_id}"
        assert params["template_id"] == "eq.template-1"
        assert params["status"] == "eq.completed"
        assert params["order"] == "started_at.desc"
        assert params["limit"] == "1"
    
    def test_get_last_notes_none(self):
        """Test a template that was never completed."""
        repo, _ = self._repo_with_rows([])
        
        assert repo.get_last_notes(uuid4(), "template-1") is None
    
    def test_update_session_exercise(self):
        """Test that only the exercise in the given session is updated."""
        repo, session = self._repo_with_rows([{"id": "se-1", "notes": "Seat 4"}])
        session_id, session_exercise_id = uuid4(), uuid4()
        
        result = repo.update_session_exercise(session_id, session_exercise_id, {"notes": "Seat 4"})
        
        assert result["notes"] == "Seat 4"
        params = session.request.call_args.kwargs["params"]
        assert params["id"] == f"eq.{session_exercise_id}"
        assert params["session_id"] == f"eq.{session_id}"
    
    def test_insert_session_exercise(self):
        """Test that the exercises after the new one move first, all in one request."""
        repo, session = self._repo_with_rows([])
        session_id, exercise_id = uuid4(), uuid4()
        
        repo.insert_session_exercise(session_id, exercise_id, 1, [
            {"id": "se-2", "exercise_id": "ex-2", "order_index": 1, "notes": "Seat 4"},
            {"id": "se-3", "exercise_id": "ex-3", "order_index": 2, "notes": None}
        ])
        
        session.request.assert_called_once()
        rows = session.request.call_args.kwargs["json"]
        assert [(r["exercise_id"], r["order_index"]) for r in rows] == [
            ("ex-3", 3), ("ex-2", 2), (str(exercise_id), 1)
        ]
        assert [r["id"] for r in rows[:2]] == ["se-3", "se-2"]
        # Only these columns are written, so notes stay as they are
        assert all(set(r) == {"id", "session_id", "exercise_id", "order_index"} for r in rows)
    
    def _repo_with_rows(self, rows):
        """Repository on a real query builder whose HTTP session answers with the given rows."""
        client = SyncPostgrestClient("http://test")
        client.session = Mock()
        client.session.request.return_value = Response(200, json=rows, request=Request("GET", "http://test"))
        return SessionRepository(client=client), client.session
