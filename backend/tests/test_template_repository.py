"""
Tests for the TemplateRepository.
"""
import pytest
from uuid import uuid4
from unittest.mock import Mock
from app.repositories.template_repository import TemplateRepository


class TestTemplateRepository:
    """Test suite for TemplateRepository class."""
    
    def test_repository_initialization(self):
        """Test that TemplateRepository initializes with correct table name."""
        repo = TemplateRepository()
        assert repo.table_name == "workout_templates"
    
    def test_repository_with_custom_client(self):
        """Test that repository can use a custom client."""
        mock_client = Mock()
        repo = TemplateRepository(client=mock_client)
        assert repo._client == mock_client
    
    def test_create_template(self):
        """Test creating a workout template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "user_id": "user-1",
            "name": "Push Day",
            "training_day": "Monday",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = TemplateRepository(client=mock_client)
        user_id = uuid4()
        result = repo.create_template(user_id, "Push Day", "Monday")
        
        assert result["name"] == "Push Day"
        assert result["training_day"] == "Monday"
        mock_client.table.assert_called_with("workout_templates")
    
    def test_create_template_strips_whitespace(self):
        """Test that create_template strips whitespace from name and training_day."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "name": "Pull Day",
            "training_day": "Wednesday"
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = TemplateRepository(client=mock_client)
        user_id = uuid4()
        result = repo.create_template(user_id, "  Pull Day  ", "  Wednesday  ")
        
        # Verify that the insert was called with stripped values
        insert_call = mock_client.table.return_value.insert.call_args
        assert insert_call[0][0]["name"] == "Pull Day"
        assert insert_call[0][0]["training_day"] == "Wednesday"
    
    def test_get_template_by_id(self):
        """Test retrieving a template by ID."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "user_id": "user-1",
            "name": "Leg Day",
            "training_day": "Friday"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.get_template_by_id(template_id, user_id)
        
        assert result is not None
        assert result["name"] == "Leg Day"
    
    def test_get_template_by_id_not_found(self):
        """Test get_template_by_id returns None when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.get_template_by_id(template_id, user_id)
        
        assert result is None
    
    def test_get_all_templates(self):
        """Test retrieving all templates for a user."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {"id": "1", "name": "Push Day", "training_day": "Monday"},
            {"id": "2", "name": "Pull Day", "training_day": "Wednesday"},
            {"id": "3", "name": "Leg Day", "training_day": "Friday"}
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        user_id = uuid4()
        result = repo.get_all_templates(user_id)
        
        assert len(result) == 3
    
    def test_update_template_name_only(self):
        """Test updating only the template name."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "name": "Updated Push Day",
            "training_day": "Monday"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.update_template(template_id, user_id, name="Updated Push Day")
        
        assert result is not None
        assert result["name"] == "Updated Push Day"
    
    def test_update_template_training_day_only(self):
        """Test updating only the training day."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "name": "Push Day",
            "training_day": "Tuesday"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.update_template(template_id, user_id, training_day="Tuesday")
        
        assert result is not None
        assert result["training_day"] == "Tuesday"
    
    def test_update_template_both_fields(self):
        """Test updating both name and training day."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "name": "New Name",
            "training_day": "New Day"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.update_template(template_id, user_id, name="New Name", training_day="New Day")
        
        assert result is not None
        assert result["name"] == "New Name"
        assert result["training_day"] == "New Day"
    
    def test_update_template_no_changes(self):
        """Test update with no changes returns existing template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "template-123",
            "name": "Push Day",
            "training_day": "Monday"
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.update_template(template_id, user_id)
        
        assert result is not None
        # Should call get_template_by_id instead of update
        mock_client.table.assert_called_with("workout_templates")
    
    def test_delete_template(self):
        """Test deleting a template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "template-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.delete_template(template_id, user_id)
        
        assert result is True
    
    def test_delete_template_not_found(self):
        """Test delete_template returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.delete_template(template_id, user_id)
        
        assert result is False
    
    def test_template_exists(self):
        """Test checking if a template exists."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "template-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.template_exists(template_id, user_id)
        
        assert result is True
    
    def test_template_not_exists(self):
        """Test template_exists returns False when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.template_exists(template_id, user_id)
        
        assert result is False
    
    def test_count_templates(self):
        """Test counting templates for a user."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.count = 5
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        user_id = uuid4()
        result = repo.count_templates(user_id)
        
        assert result == 5
    
    # Template-Exercise Association Tests
    
    def test_add_exercise_to_template(self):
        """Test adding an exercise to a template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "te-123",
            "template_id": "template-1",
            "exercise_id": "exercise-1",
            "order_index": 0
        }]
        
        mock_client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        exercise_id = uuid4()
        result = repo.add_exercise_to_template(template_id, exercise_id, 0)
        
        assert result["order_index"] == 0
        mock_client.table.assert_called_with("template_exercises")
    
    def test_get_template_exercises(self):
        """Test retrieving exercises for a template in order."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [
            {
                "id": "te-1",
                "template_id": "template-1",
                "exercise_id": "ex-1",
                "order_index": 0,
                "exercises": {"id": "ex-1", "name": "Bench Press"}
            },
            {
                "id": "te-2",
                "template_id": "template-1",
                "exercise_id": "ex-2",
                "order_index": 1,
                "exercises": {"id": "ex-2", "name": "Incline Press"}
            }
        ]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        result = repo.get_template_exercises(template_id)
        
        assert len(result) == 2
        assert result[0]["order_index"] == 0
        assert result[1]["order_index"] == 1
        # Verify order was called with "order_index"
        mock_client.table.return_value.select.return_value.eq.return_value.order.assert_called_once_with("order_index")
    
    def test_get_template_exercises_empty(self):
        """Test get_template_exercises returns empty list when no exercises."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.select.return_value.eq.return_value.order.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        result = repo.get_template_exercises(template_id)
        
        assert result == []
    
    def test_remove_exercise_from_template(self):
        """Test removing an exercise from a template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "te-123"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        exercise_id = uuid4()
        result = repo.remove_exercise_from_template(template_id, exercise_id)
        
        assert result is True
    
    def test_remove_exercise_from_template_not_found(self):
        """Test remove returns False when exercise not in template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        exercise_id = uuid4()
        result = repo.remove_exercise_from_template(template_id, exercise_id)
        
        assert result is False
    
    def test_update_exercise_order(self):
        """Test updating the order of an exercise in a template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{
            "id": "te-123",
            "template_id": "template-1",
            "exercise_id": "exercise-1",
            "order_index": 2
        }]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        exercise_id = uuid4()
        result = repo.update_exercise_order(template_id, exercise_id, 2)
        
        assert result is not None
        assert result["order_index"] == 2
    
    def test_update_exercise_order_not_found(self):
        """Test update_exercise_order returns None when not found."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.update.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        exercise_id = uuid4()
        result = repo.update_exercise_order(template_id, exercise_id, 2)
        
        assert result is None
    
    def test_clear_template_exercises(self):
        """Test clearing all exercises from a template."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = [{"id": "te-1"}, {"id": "te-2"}]
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        result = repo.clear_template_exercises(template_id)
        
        assert result is True
    
    def test_clear_template_exercises_empty(self):
        """Test clearing exercises when template has none."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = mock_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        result = repo.clear_template_exercises(template_id)
        
        assert result is True
    
    def test_set_template_exercises(self):
        """Test setting the complete list of exercises for a template."""
        mock_client = Mock()
        
        # Mock clear operation
        clear_response = Mock()
        clear_response.data = []
        
        # Mock insert operation
        insert_response = Mock()
        insert_response.data = [
            {"id": "te-1", "template_id": "t-1", "exercise_id": "ex-1", "order_index": 0},
            {"id": "te-2", "template_id": "t-1", "exercise_id": "ex-2", "order_index": 1},
            {"id": "te-3", "template_id": "t-1", "exercise_id": "ex-3", "order_index": 2}
        ]
        
        # Setup mock to return different responses for delete and insert
        def table_side_effect(table_name):
            mock_table = Mock()
            if table_name == "template_exercises":
                # For delete (clear)
                mock_delete = Mock()
                mock_delete.eq.return_value.execute.return_value = clear_response
                mock_table.delete.return_value = mock_delete
                
                # For insert
                mock_table.insert.return_value.execute.return_value = insert_response
            return mock_table
        
        mock_client.table.side_effect = table_side_effect
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        exercise_ids = [uuid4(), uuid4(), uuid4()]
        result = repo.set_template_exercises(template_id, exercise_ids)
        
        assert len(result) == 3
        assert result[0]["order_index"] == 0
        assert result[1]["order_index"] == 1
        assert result[2]["order_index"] == 2
    
    def test_set_template_exercises_empty_list(self):
        """Test setting empty list of exercises clears template."""
        mock_client = Mock()
        clear_response = Mock()
        clear_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = clear_response
        mock_client.table.return_value.delete.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        result = repo.set_template_exercises(template_id, [])
        
        assert result == []
    
    def test_get_template_with_exercises(self):
        """Test retrieving a template with all its exercises."""
        mock_client = Mock()
        
        # Mock template retrieval
        template_response = Mock()
        template_response.data = [{
            "id": "template-1",
            "name": "Push Day",
            "training_day": "Monday"
        }]
        
        # Mock exercises retrieval
        exercises_response = Mock()
        exercises_response.data = [
            {"id": "te-1", "order_index": 0, "exercises": {"name": "Bench Press"}},
            {"id": "te-2", "order_index": 1, "exercises": {"name": "Shoulder Press"}}
        ]
        
        # Setup mock to handle different queries
        def table_side_effect(table_name):
            mock_table = Mock()
            if table_name == "workout_templates":
                mock_query = Mock()
                mock_query.execute.return_value = template_response
                mock_table.select.return_value.eq.return_value.eq.return_value = mock_query
            elif table_name == "template_exercises":
                mock_query = Mock()
                mock_query.execute.return_value = exercises_response
                mock_table.select.return_value.eq.return_value.order.return_value = mock_query
            return mock_table
        
        mock_client.table.side_effect = table_side_effect
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.get_template_with_exercises(template_id, user_id)
        
        assert result is not None
        assert result["name"] == "Push Day"
        assert "exercises" in result
        assert len(result["exercises"]) == 2
    
    def test_get_template_with_exercises_not_found(self):
        """Test get_template_with_exercises returns None when template not found."""
        mock_client = Mock()
        template_response = Mock()
        template_response.data = []
        
        mock_query = Mock()
        mock_query.execute.return_value = template_response
        mock_client.table.return_value.select.return_value.eq.return_value.eq.return_value = mock_query
        
        repo = TemplateRepository(client=mock_client)
        template_id = uuid4()
        user_id = uuid4()
        result = repo.get_template_with_exercises(template_id, user_id)
        
        assert result is None
