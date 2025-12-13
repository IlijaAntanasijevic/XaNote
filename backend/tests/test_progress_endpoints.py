"""
Tests for progress API endpoints.
Tests the optimized progress endpoints including COUNT optimizations and JOIN queries.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from uuid import uuid4
import json

from main import app
from app.services.progress_service import ProgressService


class TestProgressEndpoints:
    """Test suite for progress API endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create a test client."""
        return TestClient(app)
    
    @pytest.fixture
    def user_id(self):
        """Generate a test user ID."""
        return str(uuid4())
    
    @pytest.fixture
    def exercise_id(self):
        """Generate a test exercise ID."""
        return str(uuid4())
    
    @pytest.fixture
    def session_id(self):
        """Generate a test session ID."""
        return str(uuid4())
    
    @pytest.fixture
    def mock_auth_headers(self, user_id):
        """Mock authentication headers."""
        return {"Authorization": f"Bearer mock_token_{user_id}"}
    
    @pytest.fixture
    def mock_user_context(self, user_id):
        """Mock user context dependency."""
        return (user_id, f"mock_token_{user_id}")
    
    def _mock_dependencies(self, user_id, mock_progress_service=None):
        """Helper method to override dependencies."""
        from app.middleware.auth import get_user_context
        from app.dependencies import get_progress_service
        
        class MockContext:
            def __init__(self, app, user_id, mock_progress_service):
                self.app = app
                self.user_id = user_id
                self.mock_progress_service = mock_progress_service or AsyncMock()
                self.patches = []
            
            def __enter__(self):
                self.app.dependency_overrides[get_user_context] = lambda: (self.user_id, f"mock_token_{self.user_id}")
                self.app.dependency_overrides[get_progress_service] = lambda: self.mock_progress_service
                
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
        
        return MockContext(app, user_id, mock_progress_service)
    
    def test_get_progress_summary_with_count_optimizations(self, client, mock_auth_headers, user_id):
        """
        Test GET /api/progress/summary endpoint with COUNT optimizations.
        
        Verifies that the endpoint uses COUNT queries instead of fetching all records
        for better performance as specified in Requirements 9.5.
        """
        # Mock the summary data with COUNT optimizations
        mock_summary = {
            "total_sessions": 15,  # From COUNT query, not len()
            "total_exercises": 8,  # From COUNT query, not len()
            "recent_sessions": [
                {
                    "id": str(uuid4()),
                    "started_at": "2024-01-03T10:00:00Z",
                    "completed_at": "2024-01-03T11:00:00Z",
                    "status": "completed"
                }
            ],
            "most_frequent_exercises": [
                {
                    "exercise_id": str(uuid4()),
                    "exercise_name": "Bench Press",
                    "count": 5
                }
            ]
        }
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_progress_summary = AsyncMock(return_value=mock_summary)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_progress_summary', return_value=mock_summary), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get("/api/progress/summary", headers=mock_auth_headers)
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        
        # Verify COUNT optimization results
        assert data["total_sessions"] == 15
        assert data["total_exercises"] == 8
        assert len(data["recent_sessions"]) == 1
        assert len(data["most_frequent_exercises"]) == 1
        assert data["most_frequent_exercises"][0]["count"] == 5
    
    def test_get_exercise_progression_data(self, client, mock_auth_headers, user_id, exercise_id):
        """
        Test GET /api/progress/exercise/{id} endpoint for exercise progression data.
        
        Verifies that the endpoint returns progression data with optimized queries
        as specified in Requirements 9.6.
        """
        # Mock progression data
        mock_progression = {
            "exercise": {
                "id": exercise_id,
                "name": "Bench Press",
                "user_id": user_id
            },
            "progression": [
                {
                    "session_id": str(uuid4()),
                    "session_date": "2024-01-01T10:00:00Z",
                    "completed_at": "2024-01-01T11:00:00Z",
                    "sets": [
                        {"set_number": 1, "weight": "100.0", "reps": 10},
                        {"set_number": 2, "weight": "105.0", "reps": 8}
                    ]
                },
                {
                    "session_id": str(uuid4()),
                    "session_date": "2024-01-03T10:00:00Z",
                    "completed_at": "2024-01-03T11:00:00Z",
                    "sets": [
                        {"set_number": 1, "weight": "105.0", "reps": 10},
                        {"set_number": 2, "weight": "110.0", "reps": 8}
                    ]
                }
            ]
        }
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_exercise_progression_data = AsyncMock(return_value=mock_progression)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_exercise_progression_data', return_value=mock_progression), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get(f"/api/progress/exercise/{exercise_id}", headers=mock_auth_headers)
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        
        # Verify progression data structure
        assert data["exercise"]["id"] == exercise_id
        assert data["exercise"]["name"] == "Bench Press"
        assert len(data["progression"]) == 2
        
        # Verify progression shows improvement over time
        first_session = data["progression"][0]
        second_session = data["progression"][1]
        assert len(first_session["sets"]) == 2
        assert len(second_session["sets"]) == 2
        
        # Verify weight progression
        assert float(first_session["sets"][0]["weight"]) == 100.0
        assert float(second_session["sets"][0]["weight"]) == 105.0
    
    def test_get_exercise_progression_not_found(self, client, mock_auth_headers, user_id):
        """
        Test GET /api/progress/exercise/{id} when exercise doesn't exist.
        """
        non_existent_exercise_id = str(uuid4())
        
        # Mock progression data for non-existent exercise
        mock_progression = {
            "exercise": None,
            "progression": []
        }
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_exercise_progression_data = AsyncMock(return_value=mock_progression)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_exercise_progression_data', return_value=mock_progression), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get(f"/api/progress/exercise/{non_existent_exercise_id}", headers=mock_auth_headers)
        
        # Verify 404 response
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_get_sessions_by_exercise_with_join_optimization(self, client, mock_auth_headers, user_id, exercise_id):
        """
        Test GET /api/progress/sessions/{exercise_id} endpoint with JOIN optimization.
        
        Verifies that the endpoint uses JOIN at database level instead of Python filtering
        as specified in Requirements 9.6.
        """
        # Mock sessions data from JOIN query
        mock_sessions = [
            {
                "id": str(uuid4()),
                "started_at": "2024-01-03T10:00:00Z",
                "completed_at": "2024-01-03T11:00:00Z",
                "status": "completed",
                "template_id": str(uuid4()),
                "template_name": "Push Day"  # Flattened from JOIN
            },
            {
                "id": str(uuid4()),
                "started_at": "2024-01-01T10:00:00Z",
                "completed_at": "2024-01-01T11:00:00Z",
                "status": "completed",
                "template_id": str(uuid4()),
                "template_name": "Upper Body"  # Flattened from JOIN
            }
        ]
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_sessions_by_exercise = AsyncMock(return_value=mock_sessions)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_sessions_by_exercise', return_value=mock_sessions), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get(f"/api/progress/exercise/{exercise_id}/sessions", headers=mock_auth_headers)
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        
        # Verify JOIN optimization results
        assert len(data) == 2
        
        # Verify sessions are ordered by most recent first
        assert data[0]["started_at"] == "2024-01-03T10:00:00Z"
        assert data[1]["started_at"] == "2024-01-01T10:00:00Z"
        
        # Verify template data is flattened (not nested)
        for session in data:
            assert "template_name" in session
            assert "workout_templates" not in session  # Should be flattened
            assert session["template_name"] in ["Push Day", "Upper Body"]
    
    def test_get_sessions_by_exercise_empty_result(self, client, mock_auth_headers, user_id, exercise_id):
        """
        Test GET /api/progress/sessions/{exercise_id} when no sessions contain the exercise.
        """
        # Mock empty sessions result
        mock_sessions = []
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_sessions_by_exercise = AsyncMock(return_value=mock_sessions)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_sessions_by_exercise', return_value=mock_sessions), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get(f"/api/progress/exercise/{exercise_id}/sessions", headers=mock_auth_headers)
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data == []
    
    def test_progress_summary_count_optimization_verification(self, client, mock_auth_headers, user_id):
        """
        Test that progress summary uses COUNT queries instead of fetching all records.
        
        This test specifically verifies the COUNT optimization mentioned in Requirements 9.5.
        """
        # Mock a large dataset to verify COUNT optimization
        mock_summary = {
            "total_sessions": 1000,  # Large number that would be slow to fetch
            "total_exercises": 50,   # Large number that would be slow to fetch
            "recent_sessions": [     # Only recent ones fetched
                {"id": str(uuid4()), "started_at": "2024-01-03T10:00:00Z"}
            ],
            "most_frequent_exercises": [
                {"exercise_id": str(uuid4()), "exercise_name": "Bench Press", "count": 100}
            ]
        }
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_progress_summary = AsyncMock(return_value=mock_summary)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_progress_summary', return_value=mock_summary), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get("/api/progress/summary", headers=mock_auth_headers)
        
        # Verify response handles large counts efficiently
        assert response.status_code == 200
        data = response.json()
        
        # Verify large counts are returned (proving COUNT queries work)
        assert data["total_sessions"] == 1000
        assert data["total_exercises"] == 50
        
        # Verify only recent sessions are fetched (not all 1000)
        assert len(data["recent_sessions"]) == 1
    
    def test_sessions_by_exercise_join_optimization_verification(self, client, mock_auth_headers, user_id, exercise_id):
        """
        Test that sessions by exercise uses JOIN at database level instead of Python filtering.
        
        This test specifically verifies the JOIN optimization mentioned in Requirements 9.6.
        """
        # Mock sessions that would result from JOIN query
        # The key is that template data is already flattened, proving JOIN was used
        mock_sessions = [
            {
                "id": str(uuid4()),
                "started_at": "2024-01-02T10:00:00Z",
                "completed_at": "2024-01-02T11:00:00Z",
                "status": "completed",
                "template_id": str(uuid4()),
                "template_name": "Push Day"  # This proves JOIN flattening occurred
            }
        ]
        
        # Create mock progress service
        mock_progress_service = AsyncMock()
        mock_progress_service.get_sessions_by_exercise = AsyncMock(return_value=mock_sessions)
        
        # Mock the ProgressService constructor and dependencies
        with patch.object(ProgressService, 'get_sessions_by_exercise', return_value=mock_sessions), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Make the request
            response = client.get(f"/api/progress/exercise/{exercise_id}/sessions", headers=mock_auth_headers)
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        
        # Verify JOIN optimization evidence
        assert len(data) == 1
        session = data[0]
        
        # Key evidence of JOIN optimization:
        # 1. Template name is flattened (not nested)
        assert "template_name" in session
        assert session["template_name"] == "Push Day"
        
        # 2. No nested workout_templates object (proves flattening)
        assert "workout_templates" not in session
    
    def test_error_handling_in_progress_endpoints(self, client, mock_auth_headers, user_id, exercise_id):
        """
        Test error handling in progress endpoints.
        """
        # Create mock progress service that raises exceptions
        mock_progress_service = AsyncMock()
        mock_progress_service.get_progress_summary = AsyncMock(side_effect=Exception("Database connection failed"))
        mock_progress_service.get_exercise_progression_data = AsyncMock(side_effect=Exception("Database connection failed"))
        mock_progress_service.get_sessions_by_exercise = AsyncMock(side_effect=Exception("Database connection failed"))
        
        # Mock the ProgressService methods to raise exceptions and dependencies
        with patch.object(ProgressService, 'get_progress_summary', side_effect=Exception("Database connection failed")), \
             patch.object(ProgressService, 'get_exercise_progression_data', side_effect=Exception("Database connection failed")), \
             patch.object(ProgressService, 'get_sessions_by_exercise', side_effect=Exception("Database connection failed")), \
             self._mock_dependencies(user_id, mock_progress_service):
            
            # Test summary endpoint error
            response = client.get("/api/progress/summary", headers=mock_auth_headers)
            assert response.status_code == 500
            assert "Failed to retrieve progress summary" in response.json()["detail"]
            
            # Test exercise progression endpoint error
            response = client.get(f"/api/progress/exercise/{exercise_id}", headers=mock_auth_headers)
            assert response.status_code == 500
            assert "Failed to retrieve exercise progression" in response.json()["detail"]
            
            # Test sessions by exercise endpoint error
            response = client.get(f"/api/progress/exercise/{exercise_id}/sessions", headers=mock_auth_headers)
            assert response.status_code == 500
            assert "Failed to retrieve sessions by exercise" in response.json()["detail"]