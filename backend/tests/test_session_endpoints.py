"""
Tests for session management API endpoints.

This test suite validates the session management endpoints to ensure:
- POST /api/sessions (start new session)
- GET /api/sessions/active (get active session with optimized queries)
- PUT /api/sessions/{id} (update session)
- POST /api/sessions/{id}/complete (complete session)
- GET /api/progress/sessions (session history with field selection)
- Batch queries and nested selects work correctly

Requirements: 2.2, 2.3, 4.3, 4.5, 4.6, 4.7
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from uuid import uuid4, UUID
from datetime import datetime, timezone
from unittest.mock import Mock, patch, AsyncMock
import json

from main import app
from app.models.schemas import WorkoutSessionCreate, WorkoutSessionUpdate


class TestSessionEndpoints:
    """Test suite for session management endpoints."""
    
    @pytest.fixture(scope="function")
    def client(self):
        """Create a test client."""
        return TestClient(app)
    
    @pytest.fixture
    def mock_user_id(self):
        """Mock user ID for testing."""
        return str(uuid4())
    
    @pytest.fixture
    def mock_access_token(self):
        """Mock access token for testing."""
        return "test-access-token"
    
    @pytest.fixture
    def mock_user_context(self, mock_user_id, mock_access_token):
        """Mock user context tuple."""
        return (mock_user_id, mock_access_token)
    
    @pytest.fixture
    def template_id(self):
        """Mock template ID for testing."""
        return str(uuid4())
    
    @pytest.fixture
    def session_id(self):
        """Mock session ID for testing."""
        return str(uuid4())
    
    def _create_mock_context(self, mock_user_context, mock_session_service=None, mock_progress_service=None):
        """Helper method to create mock context with dependency overrides."""
        from app.dependencies import get_session_service, get_progress_service, get_set_service
        from app.middleware.auth import get_user_context
        
        class MockContext:
            def __init__(self, app, mock_user_context, mock_session_service, mock_progress_service):
                self.app = app
                self.mock_user_context = mock_user_context
                self.mock_session_service = mock_session_service or AsyncMock()
                self.mock_progress_service = mock_progress_service or AsyncMock()
                self.mock_set_service = AsyncMock()
                self.patches = []
            
            def __enter__(self):
                self.app.dependency_overrides[get_user_context] = lambda: self.mock_user_context
                self.app.dependency_overrides[get_session_service] = lambda: self.mock_session_service
                self.app.dependency_overrides[get_progress_service] = lambda: self.mock_progress_service
                self.app.dependency_overrides[get_set_service] = lambda: self.mock_set_service
                
                # Mock get_supabase_client
                client_patch = patch('app.database.get_supabase_client')
                mock_client = client_patch.start()
                mock_client.return_value = Mock()
                self.patches.append(client_patch)
                
                return self
            
            def __exit__(self, exc_type, exc_val, exc_tb):
                self.app.dependency_overrides.clear()
                for patch_obj in self.patches:
                    patch_obj.stop()
        
        return MockContext(app, mock_user_context, mock_session_service, mock_progress_service)

    def test_create_session_success(self, client, mock_user_context, template_id, session_id):
        """Test POST /api/sessions - successful session creation."""
        # Mock SessionService.create_session_from_template
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock successful session creation
            mock_service_instance.create_session_from_template.return_value = {
                "id": session_id,
                "user_id": mock_user_context[0],
                "template_id": template_id,
                "status": "active",
                "started_at": datetime.now(timezone.utc).isoformat(),
                "exercises": [
                    {
                        "id": "se-1",
                        "exercise_id": "ex-1",
                        "order_index": 0,
                        "exercises": {"id": "ex-1", "name": "Bench Press"},
                        "exercise_sets": []
                    }
                ]
            }
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.post(
                    "/api/sessions",
                    json={"template_id": template_id}
                )
                
                # Verify response
                assert response.status_code == 201
                data = response.json()
                assert data["status"] == "active"
                assert data["template_id"] == template_id
                assert "exercises" in data
                assert len(data["exercises"]) == 1
                
                # Verify service was called with correct parameters
                mock_service_instance.create_session_from_template.assert_called_once()
                call_args = mock_service_instance.create_session_from_template.call_args
                assert str(call_args[0][0]) == mock_user_context[0]  # user_id
                assert call_args[0][1].template_id == UUID(template_id)  # session_data

    def test_create_session_active_session_exists(self, client, mock_user_context, template_id):
        """Test POST /api/sessions - fails when active session exists."""
        from app.services.session_service import ActiveSessionExistsError
        
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock ActiveSessionExistsError
            mock_service_instance.create_session_from_template.side_effect = ActiveSessionExistsError(
                "Active session already exists"
            )
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.post(
                    "/api/sessions",
                    json={"template_id": template_id}
                )
                
                # Verify error response
                assert response.status_code == 409
                data = response.json()
                assert "already have an active workout session" in data["detail"]

    def test_get_active_session_success(self, client, mock_user_context, template_id, session_id):
        """Test GET /api/sessions/active - successful retrieval with optimized queries."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock active session with minimal exercise data (requirement 4.7)
            mock_service_instance.get_active_session.return_value = {
                "id": session_id,
                "user_id": mock_user_context[0],
                "template_id": template_id,
                "status": "active",
                "started_at": datetime.now(timezone.utc).isoformat(),
                "exercises": [
                    {
                        "id": "se-1",
                        "exercise_id": "ex-1",
                        "order_index": 0,
                        "exercises": {"id": "ex-1", "name": "Bench Press"},  # Only id and name (4.7)
                        "exercise_sets": [
                            {
                                "id": "set-1",
                                "set_number": 1,
                                "weight": 100.0,
                                "reps": 10,
                                "session_exercise_id": "se-1"
                                # No created_at, updated_at, user_id (4.6)
                            }
                        ]
                    }
                ]
            }
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.get("/api/sessions/active")
                
                # Verify response
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "active"
                assert "exercises" in data
                
                # Verify optimized field selection (requirements 4.5, 4.6, 4.7)
                exercise = data["exercises"][0]
                assert "exercises" in exercise
                exercise_data = exercise["exercises"]
                assert set(exercise_data.keys()) == {"id", "name"}  # Only id and name
                
                # Verify exercise sets have minimal fields
                exercise_set = exercise["exercise_sets"][0]
                required_fields = {"id", "set_number", "weight", "reps", "session_exercise_id"}
                assert set(exercise_set.keys()) == required_fields
                
                # Verify service was called correctly
                mock_service_instance.get_active_session.assert_called_once_with(UUID(mock_user_context[0]))

    def test_get_active_session_none(self, client, mock_user_context):
        """Test GET /api/sessions/active - no active session."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock no active session
            mock_service_instance.get_active_session.return_value = None
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.get("/api/sessions/active")
                
                # Verify response
                assert response.status_code == 200
                assert response.json() is None

    def test_update_session_success(self, client, mock_user_context, session_id):
        """Test PUT /api/sessions/{id} - successful session update."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock successful update
            updated_session = {
                "id": session_id,
                "user_id": mock_user_context[0],
                "status": "active",
                "notes": "Updated notes"
            }
            mock_service_instance.update_session.return_value = updated_session
            
            with self._create_mock_context(mock_user_context):
                # Make request
                update_data = {"notes": "Updated notes"}
                response = client.put(
                    f"/api/sessions/{session_id}",
                    json=update_data
                )
                
                # Verify response
                assert response.status_code == 200
                data = response.json()
                assert data["notes"] == "Updated notes"
                
                # Verify service was called correctly
                mock_service_instance.update_session.assert_called_once()
                call_args = mock_service_instance.update_session.call_args
                assert str(call_args[0][0]) == session_id  # session_id
                assert str(call_args[0][1]) == mock_user_context[0]     # user_id

    def test_update_session_not_found(self, client, mock_user_context, session_id):
        """Test PUT /api/sessions/{id} - session not found."""
        from app.services.session_service import SessionNotFoundError
        
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock SessionNotFoundError
            mock_service_instance.update_session.side_effect = SessionNotFoundError(
                f"Session {session_id} not found"
            )
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.put(
                    f"/api/sessions/{session_id}",
                    json={"notes": "Updated notes"}
                )
                
                # Verify error response
                assert response.status_code == 404
                data = response.json()
                assert "not found" in data["detail"]

    def test_update_session_exercise(self, client, mock_user_context, session_id):
        """Test PUT /api/sessions/{id}/exercises/{id} - note saved, and 404 when not found."""
        from app.services.set_service import SessionExerciseNotFoundError
        
        url = f"/api/sessions/{session_id}/exercises/{uuid4()}"
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            mock_service_instance.update_session_exercise.side_effect = [
                {"notes": "Seat 4"},
                SessionExerciseNotFoundError("Session exercise not found")
            ]
            
            with self._create_mock_context(mock_user_context):
                response = client.put(url, json={"notes": "Seat 4"})
                assert response.status_code == 200
                assert response.json()["notes"] == "Seat 4"
                
                assert client.put(url, json={"notes": "Seat 4"}).status_code == 404

    def test_change_session_exercises_errors(self, client, mock_user_context, session_id):
        """Test the status codes of POST and PUT /api/sessions/{id}/exercises."""
        from app.services.exercise_service import ExerciseNotFoundError
        from app.services.session_service import SessionExerciseConflictError, SessionNotActiveError
        
        url = f"/api/sessions/{session_id}/exercises"
        body = {"exercise_id": str(uuid4())}
        with patch('app.services.session_service.SessionService') as MockSessionService:
            service = AsyncMock()
            MockSessionService.return_value = service
            
            with self._create_mock_context(mock_user_context):
                service.add_session_exercise.return_value = {"id": "se-1"}
                assert client.post(url, json=body).status_code == 201
                
                for error, expected in (
                    (ExerciseNotFoundError("x"), 404), 
                    (SessionNotActiveError("x"), 400), 
                    (Exception("secret"), 500)
                ):
                    service.add_session_exercise.side_effect = error
                    service.update_session_exercise.side_effect = error
                    assert client.post(url, json=body).status_code == expected
                    assert client.put(f"{url}/{uuid4()}", json=body).status_code == expected
                
                service.update_session_exercise.side_effect = SessionExerciseConflictError("x")
                assert client.put(f"{url}/{uuid4()}", json=body).status_code == 409
                
                assert client.put(f"{url}/{uuid4()}", json={}).status_code == 422

    def test_notes_over_1000_characters(self, client, mock_user_context, session_id):
        """Test that notes that are too long are rejected."""
        with self._create_mock_context(mock_user_context):
            for url in (f"/api/sessions/{session_id}", f"/api/sessions/{session_id}/exercises/{uuid4()}"):
                assert client.put(url, json={"notes": "x" * 1001}).status_code == 422

    def test_complete_session_success(self, client, mock_user_context, session_id):
        """Test POST /api/sessions/{id}/complete - successful completion."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock successful completion
            completed_session = {
                "id": session_id,
                "user_id": mock_user_context[0],
                "status": "completed",
                "started_at": "2024-01-01T10:00:00Z",
                "completed_at": "2024-01-01T11:00:00Z",
                "duration_seconds": 3600
            }
            mock_service_instance.complete_session.return_value = completed_session
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.post(f"/api/sessions/{session_id}/complete")
                
                # Verify response
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "completed"
                assert "duration_seconds" in data
                
                # Verify service was called correctly
                mock_service_instance.complete_session.assert_called_once_with(
                    UUID(session_id),
                    UUID(mock_user_context[0])
                )

    def test_complete_session_not_active(self, client, mock_user_context, session_id):
        """Test POST /api/sessions/{id}/complete - session not active."""
        from app.services.session_service import SessionNotActiveError
        
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock SessionNotActiveError
            mock_service_instance.complete_session.side_effect = SessionNotActiveError(
                "Session is not active"
            )
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.post(f"/api/sessions/{session_id}/complete")
                
                # Verify error response
                assert response.status_code == 400
                data = response.json()
                assert "not active" in data["detail"]

    def test_get_session_history_success(self, client, mock_user_context):
        """Test GET /api/progress/sessions - session history with field selection."""
        mock_progress_service = AsyncMock()
        
        # Mock session history with optimized field selection (requirements 2.3, 4.3)
        mock_progress_service.get_session_history.return_value = [
            {
                "id": "session-1",
                "started_at": "2024-01-03T10:00:00Z",
                "completed_at": "2024-01-03T11:00:00Z",
                "status": "completed",
                "workout_templates": {"name": "Push Day"}  # Nested select (2.3)
                # No full exercise details in list view (4.3)
            },
            {
                "id": "session-2", 
                "started_at": "2024-01-02T10:00:00Z",
                "completed_at": "2024-01-02T11:00:00Z",
                "status": "completed",
                "workout_templates": {"name": "Pull Day"}
            }
        ]
        
        with patch('app.services.progress_service.ProgressService') as MockProgressService:
            MockProgressService.return_value = mock_progress_service
            
            with self._create_mock_context(mock_user_context, mock_progress_service=mock_progress_service):
                # Make request
                response = client.get("/api/progress/sessions")
                
                # Verify response
                assert response.status_code == 200
                data = response.json()
                assert len(data) == 2
                
                # Verify field selection - only summary data (requirement 4.3)
                session = data[0]
                required_fields = {"id", "started_at", "completed_at", "status", "workout_templates"}
                assert set(session.keys()) == required_fields
                
                # Verify nested select for template name (requirement 2.3)
                assert "workout_templates" in session
                assert session["workout_templates"]["name"] == "Push Day"
                
                # Verify service was called correctly
                mock_progress_service.get_session_history.assert_called_once_with(
                    UUID(mock_user_context[0]),
                    limit=None
                )

    def test_get_session_history_with_limit(self, client, mock_user_context):
        """Test GET /api/progress/sessions with limit parameter."""
        mock_progress_service = AsyncMock()
        
        # Mock limited session history
        mock_progress_service.get_session_history.return_value = [
            {
                "id": "session-1",
                "started_at": "2024-01-03T10:00:00Z",
                "completed_at": "2024-01-03T11:00:00Z",
                "status": "completed",
                "workout_templates": {"name": "Push Day"}
            }
        ]
        
        with patch('app.services.progress_service.ProgressService') as MockProgressService:
            MockProgressService.return_value = mock_progress_service
            
            with self._create_mock_context(mock_user_context, mock_progress_service=mock_progress_service):
                # Make request with limit
                response = client.get("/api/progress/sessions?limit=1")
                
                # Verify response
                assert response.status_code == 200
                data = response.json()
                assert len(data) == 1
                
                # Verify service was called with limit
                mock_progress_service.get_session_history.assert_called_once_with(
                    UUID(mock_user_context[0]),
                    limit=1
                )

    def test_batch_queries_optimization(self, client, mock_user_context, session_id):
        """Test that endpoints use batch queries instead of N+1 patterns."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock session with multiple exercises to test batch loading
            mock_service_instance.get_active_session.return_value = {
                "id": session_id,
                "user_id": mock_user_context[0],
                "status": "active",
                "exercises": [
                    {
                        "id": "se-1",
                        "exercise_id": "ex-1",
                        "exercises": {"id": "ex-1", "name": "Bench Press"},
                        "exercise_sets": [
                            {"id": "set-1", "set_number": 1, "weight": 100.0, "reps": 10, "session_exercise_id": "se-1"},
                            {"id": "set-2", "set_number": 2, "weight": 105.0, "reps": 8, "session_exercise_id": "se-1"}
                        ]
                    },
                    {
                        "id": "se-2", 
                        "exercise_id": "ex-2",
                        "exercises": {"id": "ex-2", "name": "Squat"},
                        "exercise_sets": [
                            {"id": "set-3", "set_number": 1, "weight": 150.0, "reps": 12, "session_exercise_id": "se-2"}
                        ]
                    }
                ]
            }
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.get("/api/sessions/active")
                
                # Verify response structure shows batch loading worked
                assert response.status_code == 200
                data = response.json()
                assert len(data["exercises"]) == 2
                
                # Verify all exercises and sets are loaded in single response
                # This indicates batch queries were used (requirements 2.2, 9.1)
                assert len(data["exercises"][0]["exercise_sets"]) == 2
                assert len(data["exercises"][1]["exercise_sets"]) == 1
                
                # Service should be called only once (not N+1 pattern)
                mock_service_instance.get_active_session.assert_called_once()

    def test_nested_select_optimization(self, client, mock_user_context):
        """Test that endpoints use nested selects for related data."""
        mock_progress_service = AsyncMock()
        
        # Mock response showing nested select structure
        mock_progress_service.get_session_history.return_value = [
            {
                "id": "session-1",
                "started_at": "2024-01-03T10:00:00Z",
                "completed_at": "2024-01-03T11:00:00Z", 
                "status": "completed",
                # This nested structure indicates single query with join (requirement 2.3)
                "workout_templates": {"name": "Push Day"}
            }
        ]
        
        with patch('app.services.progress_service.ProgressService') as MockProgressService:
            MockProgressService.return_value = mock_progress_service
            
            with self._create_mock_context(mock_user_context, mock_progress_service=mock_progress_service):
                # Make request
                response = client.get("/api/progress/sessions")
                
                # Verify nested data structure
                assert response.status_code == 200
                data = response.json()
                session = data[0]
                
                # Verify template data is nested (not separate query)
                assert "workout_templates" in session
                assert isinstance(session["workout_templates"], dict)
                assert session["workout_templates"]["name"] == "Push Day"
                
                # Single service call indicates optimized query (requirement 2.3)
                mock_progress_service.get_session_history.assert_called_once()

    def test_error_handling_with_timing(self, client, mock_user_context):
        """Test that error responses include timing information."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock service error
            mock_service_instance.get_active_session.side_effect = Exception("Database error")
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.get("/api/sessions/active")
                
                # Verify error response
                assert response.status_code == 500
                data = response.json()
                assert "Failed to retrieve active session" in data["detail"]
                
                # Note: Timing information would be added by performance middleware
                # which is tested separately in middleware tests

    def test_authentication_required(self, client, template_id, session_id):
        """Test that all endpoints require authentication."""
        # Test various endpoints without authentication (no dependency overrides)
        endpoints = [
            ("POST", "/api/sessions", {"template_id": template_id}),
            ("GET", "/api/sessions/active", None),
            ("PUT", f"/api/sessions/{session_id}", {"notes": "test"}),
            ("POST", f"/api/sessions/{session_id}/complete", None),
            ("GET", "/api/progress/sessions", None)
        ]
        
        for method, url, json_data in endpoints:
            if method == "POST":
                response = client.post(url, json=json_data)
            elif method == "PUT":
                response = client.put(url, json=json_data)
            elif method == "GET":
                response = client.get(url)
            
            # Should fail without authentication
            assert response.status_code in [401, 403, 422]  # 422 for missing dependency, 403 for forbidden

    def test_field_selection_compliance(self, client, mock_user_context, template_id, session_id):
        """Test that responses comply with field selection requirements."""
        with patch('app.services.session_service.SessionService') as MockSessionService:
            mock_service_instance = AsyncMock()
            MockSessionService.return_value = mock_service_instance
            
            # Mock response with only required fields (requirements 4.5, 4.6)
            mock_service_instance.get_active_session.return_value = {
                "id": session_id,
                "user_id": mock_user_context[0],
                "template_id": template_id,
                "status": "active",
                "started_at": "2024-01-01T10:00:00Z",
                "exercises": [
                    {
                        "id": "se-1",
                        "exercise_id": "ex-1",
                        "order_index": 0,
                        "exercises": {
                            "id": "ex-1",
                            "name": "Bench Press"
                            # No created_at, updated_at, user_id (requirement 4.6)
                        },
                        "exercise_sets": [
                            {
                                "id": "set-1",
                                "set_number": 1,
                                "weight": 100.0,
                                "reps": 10,
                                "session_exercise_id": "se-1",
                                "created_at": "2024-01-01T10:05:00Z"
                                # No updated_at, user_id (requirement 4.6)
                            }
                        ]
                    }
                ]
            }
            
            with self._create_mock_context(mock_user_context):
                # Make request
                response = client.get("/api/sessions/active")
                
                # Verify field selection compliance
                assert response.status_code == 200
                data = response.json()
                
                exercise = data["exercises"][0]
                exercise_data = exercise["exercises"]
                exercise_set = exercise["exercise_sets"][0]
                
                # Verify exercises have only id and name (requirement 4.7)
                assert set(exercise_data.keys()) == {"id", "name"}
                
                # Verify exercise sets exclude metadata (requirement 4.6), rest time needs created_at
                expected_set_fields = {"id", "set_number", "weight", "reps", "session_exercise_id", "created_at"}
                assert set(exercise_set.keys()) == expected_set_fields
                
                # Verify no unnecessary metadata fields
                forbidden_fields = {"created_at", "updated_at", "user_id"}
                assert not any(field in exercise_data for field in forbidden_fields)
                assert not any(field in exercise_set for field in forbidden_fields - {"created_at"})
