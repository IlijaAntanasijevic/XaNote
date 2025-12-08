"""
Tests for ProgressionService.
"""
import pytest
from uuid import uuid4
from decimal import Decimal
from unittest.mock import Mock, MagicMock

from app.services.progression_service import ProgressionService


def test_check_and_mark_progression_all_sets_meet_target():
    """Test that exercises are marked for progression when all sets meet target reps."""
    session_id = uuid4()
    session_exercise_id = uuid4()
    
    # Mock client and repositories
    mock_client = Mock()
    mock_set_repo = Mock()
    
    # Mock session_exercises query
    mock_se_response = Mock()
    mock_se_response.data = [{"id": str(session_exercise_id), "exercise_id": "ex-1"}]
    mock_client.table.return_value.select.return_value.eq.return_value.execute.return_value = mock_se_response
    
    # Mock sets that all meet target (12 reps)
    mock_set_repo.get_sets_by_session_exercise.return_value = [
        {"set_number": 1, "weight": 100.0, "reps": 12},
        {"set_number": 2, "weight": 100.0, "reps": 13},
        {"set_number": 3, "weight": 100.0, "reps": 12}
    ]
    
    # Mock update query
    mock_update_response = Mock()
    mock_update_response.data = [{"id": str(session_exercise_id), "needs_progression": True}]
    mock_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
    
    # Create service with mocks
    service = ProgressionService(mock_client)
    service.set_repository = mock_set_repo
    
    # Check and mark progression
    marked = service.check_and_mark_progression(session_id)
    
    # Verify exercise was marked
    assert len(marked) == 1
    assert marked[0] == session_exercise_id


def test_check_and_mark_progression_incomplete_sets():
    """Test that exercises are NOT marked for progression when any set fails to meet target."""
    session_id = uuid4()
    session_exercise_id = uuid4()
    
    # Mock client and repositories
    mock_client = Mock()
    mock_set_repo = Mock()
    
    # Mock session_exercises query
    mock_se_response = Mock()
    mock_se_response.data = [{"id": str(session_exercise_id), "exercise_id": "ex-1"}]
    mock_client.table.return_value.select.return_value.eq.return_value.execute.return_value = mock_se_response
    
    # Mock sets where one fails to meet target (12 reps)
    mock_set_repo.get_sets_by_session_exercise.return_value = [
        {"set_number": 1, "weight": 150.0, "reps": 12},
        {"set_number": 2, "weight": 150.0, "reps": 10},  # Fails target
        {"set_number": 3, "weight": 150.0, "reps": 12}
    ]
    
    # Mock update query
    mock_update_response = Mock()
    mock_update_response.data = [{"id": str(session_exercise_id), "needs_progression": False}]
    mock_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
    
    # Create service with mocks
    service = ProgressionService(mock_client)
    service.set_repository = mock_set_repo
    
    # Check and mark progression
    marked = service.check_and_mark_progression(session_id)
    
    # Verify exercise was NOT marked
    assert len(marked) == 0


def test_check_and_mark_progression_no_sets():
    """Test that exercises with no sets are not marked for progression."""
    session_id = uuid4()
    session_exercise_id = uuid4()
    
    # Mock client and repositories
    mock_client = Mock()
    mock_set_repo = Mock()
    
    # Mock session_exercises query
    mock_se_response = Mock()
    mock_se_response.data = [{"id": str(session_exercise_id), "exercise_id": "ex-1"}]
    mock_client.table.return_value.select.return_value.eq.return_value.execute.return_value = mock_se_response
    
    # Mock no sets
    mock_set_repo.get_sets_by_session_exercise.return_value = []
    
    # Create service with mocks
    service = ProgressionService(mock_client)
    service.set_repository = mock_set_repo
    
    # Check and mark progression
    marked = service.check_and_mark_progression(session_id)
    
    # Verify exercise was NOT marked
    assert len(marked) == 0


def test_get_exercises_needing_progression():
    """Test retrieving exercises that need progression."""
    session_id = uuid4()
    exercise_id = uuid4()
    
    # Mock client
    mock_client = Mock()
    
    # Mock query response
    mock_response = Mock()
    mock_response.data = [
        {"id": "se-1", "exercise_id": str(exercise_id), "needs_progression": True}
    ]
    mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value.execute.return_value = mock_response
    
    # Create service
    service = ProgressionService(mock_client)
    
    # Get exercises needing progression
    exercises = service.get_exercises_needing_progression(session_id)
    
    # Verify result
    assert len(exercises) == 1
    assert exercises[0]["exercise_id"] == str(exercise_id)
    assert exercises[0]["needs_progression"] is True


def test_clear_progression_on_weight_increase():
    """Test that progression indicator is cleared when weight is increased."""
    current_session_exercise_id = uuid4()
    previous_session_exercise_id = uuid4()
    
    # Mock client and repositories
    mock_client = Mock()
    mock_set_repo = Mock()
    
    # Mock sets from previous session (100 kg)
    mock_set_repo.get_sets_by_session_exercise.side_effect = [
        # Current session sets (105 kg - increased)
        [
            {"set_number": 1, "weight": 105.0, "reps": 10},
            {"set_number": 2, "weight": 105.0, "reps": 10}
        ],
        # Previous session sets (100 kg)
        [
            {"set_number": 1, "weight": 100.0, "reps": 12},
            {"set_number": 2, "weight": 100.0, "reps": 12}
        ]
    ]
    
    # Mock update query
    mock_update_response = Mock()
    mock_update_response.data = [{"id": str(current_session_exercise_id), "needs_progression": False}]
    mock_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
    
    # Create service with mocks
    service = ProgressionService(mock_client)
    service.set_repository = mock_set_repo
    
    # Clear progression on weight increase
    cleared = service.clear_progression_on_weight_increase(
        current_session_exercise_id,
        previous_session_exercise_id
    )
    
    # Verify progression was cleared
    assert cleared


def test_multiple_exercises_mixed_progression():
    """Test progression marking with multiple exercises where some meet target and some don't."""
    session_id = uuid4()
    se_id_1 = uuid4()
    se_id_2 = uuid4()
    se_id_3 = uuid4()
    
    # Mock client and repositories
    mock_client = Mock()
    mock_set_repo = Mock()
    
    # Mock session_exercises query
    mock_se_response = Mock()
    mock_se_response.data = [
        {"id": str(se_id_1), "exercise_id": "ex-1"},
        {"id": str(se_id_2), "exercise_id": "ex-2"},
        {"id": str(se_id_3), "exercise_id": "ex-3"}
    ]
    mock_client.table.return_value.select.return_value.eq.return_value.execute.return_value = mock_se_response
    
    # Mock sets for each exercise
    def get_sets_side_effect(session_exercise_id):
        if session_exercise_id == se_id_1:
            # All sets meet target
            return [
                {"set_number": 1, "weight": 100.0, "reps": 12},
                {"set_number": 2, "weight": 100.0, "reps": 13}
            ]
        elif session_exercise_id == se_id_2:
            # One set fails target
            return [
                {"set_number": 1, "weight": 80.0, "reps": 12},
                {"set_number": 2, "weight": 80.0, "reps": 9}
            ]
        elif session_exercise_id == se_id_3:
            # All sets meet target
            return [
                {"set_number": 1, "weight": 120.0, "reps": 15},
                {"set_number": 2, "weight": 120.0, "reps": 14},
                {"set_number": 3, "weight": 120.0, "reps": 12}
            ]
        return []
    
    mock_set_repo.get_sets_by_session_exercise.side_effect = get_sets_side_effect
    
    # Mock update query
    mock_update_response = Mock()
    mock_update_response.data = [{"id": "updated"}]
    mock_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
    
    # Create service with mocks
    service = ProgressionService(mock_client)
    service.set_repository = mock_set_repo
    
    # Check and mark progression
    marked = service.check_and_mark_progression(session_id)
    
    # Verify only exercises 1 and 3 are marked (0 and 2 in the list)
    assert len(marked) == 2
    assert se_id_1 in marked
    assert se_id_3 in marked
    assert se_id_2 not in marked
