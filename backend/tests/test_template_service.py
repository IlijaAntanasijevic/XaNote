"""
Tests for TemplateService.
"""
import pytest
from uuid import uuid4
from unittest.mock import Mock
from app.services.template_service import TemplateService, TemplateNotFoundError
from app.models.schemas import WorkoutTemplateCreate, WorkoutTemplateUpdate


class TestTemplateService:
    """Test suite for TemplateService class."""
    
    @pytest.mark.asyncio
    async def test_create_template_basic(self):
        """Test creating a basic template without exercises."""
        mock_repo = Mock()
        mock_repo.create_template.return_value = {
            "id": "template-123",
            "user_id": "user-1",
            "name": "Push Day",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        template_data = WorkoutTemplateCreate(
            name="Push Day"
        )
        result = await service.create_template(user_id, template_data)
        
        assert result["name"] == "Push Day"
        assert "exercises" in result
        assert result["exercises"] == []
        mock_repo.create_template.assert_called_once_with(user_id, "Push Day")
    
    @pytest.mark.asyncio
    async def test_create_template_with_exercises(self):
        """Test creating a template with exercises."""
        exercise_ids = [uuid4(), uuid4()]
        template_id = uuid4()
        mock_repo = Mock()
        mock_repo.create_template.return_value = {
            "id": str(template_id),
            "user_id": "user-1",
            "name": "Pull Day",
            "training_day": "Wednesday",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }
        mock_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "user_id": "user-1",
            "name": "Pull Day",
            "training_day": "Wednesday",
            "exercises": [
                {"id": "ex-1", "exercise_id": str(exercise_ids[0]), "order_index": 0},
                {"id": "ex-2", "exercise_id": str(exercise_ids[1]), "order_index": 1}
            ]
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        template_data = WorkoutTemplateCreate(
            name="Pull Day",
            training_day="Wednesday"
        )
        result = await service.create_template(user_id, template_data, exercise_ids)
        
        assert result["name"] == "Pull Day"
        assert len(result["exercises"]) == 2
        mock_repo.set_template_exercises.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_template_without_its_exercises(self):
        """Test that no empty template is left when saving its exercises fails."""
        template_id, user_id = uuid4(), uuid4()
        service = TemplateService()
        service.repository = Mock()
        service.repository.create_template.return_value = {"id": str(template_id)}
        service.repository.set_template_exercises.side_effect = ConnectionError("Connection lost")
        
        with pytest.raises(ConnectionError):
            await service.create_template(user_id, WorkoutTemplateCreate(name="Push Day"), [uuid4()])
        
        service.repository.delete_template.assert_called_once_with(template_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_template(self):
        """Test retrieving a template by ID."""
        mock_repo = Mock()
        template_id = uuid4()
        mock_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "user_id": "user-1",
            "name": "Leg Day",
            "training_day": "Friday",
            "exercises": []
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.get_template(template_id, user_id)
        
        assert result["name"] == "Leg Day"
        assert result["training_day"] == "Friday"
        mock_repo.get_template_with_exercises.assert_called_once_with(template_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_template_not_found(self):
        """Test retrieving a non-existent template raises error."""
        mock_repo = Mock()
        mock_repo.get_template_with_exercises.return_value = None
        
        service = TemplateService()
        service.repository = mock_repo
        
        template_id = uuid4()
        user_id = uuid4()
        
        with pytest.raises(TemplateNotFoundError):
            await service.get_template(template_id, user_id)
    
    @pytest.mark.asyncio
    async def test_get_all_templates(self):
        """Test retrieving all templates for a user."""
        mock_repo = Mock()
        mock_repo.get_all_templates.return_value = [
            {"id": "1", "name": "Push Day", "training_day": "Monday"},
            {"id": "2", "name": "Pull Day", "training_day": "Wednesday"},
            {"id": "3", "name": "Leg Day", "training_day": "Friday"}
        ]
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.get_all_templates(user_id)
        
        assert len(result) == 3
        names = [t["name"] for t in result]
        assert "Push Day" in names
        assert "Pull Day" in names
        mock_repo.get_all_templates.assert_called_once_with(user_id)
    
    @pytest.mark.asyncio
    async def test_update_template(self):
        """Test updating a template's name."""
        mock_repo = Mock()
        template_id = uuid4()
        mock_repo.update_template.return_value = {
            "id": str(template_id),
            "user_id": "user-1",
            "name": "Upper Body",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-02T00:00:00"
        }
        mock_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "user_id": "user-1",
            "name": "Upper Body",
            "exercises": []
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        update_data = WorkoutTemplateUpdate(
            name="Upper Body"
        )
        result = await service.update_template(template_id, user_id, update_data)
        
        assert result["name"] == "Upper Body"
        mock_repo.update_template.assert_called_once_with(
            template_id, user_id, "Upper Body"
        )
    
    @pytest.mark.asyncio
    async def test_update_template_not_found(self):
        """Test updating a non-existent template raises error."""
        mock_repo = Mock()
        mock_repo.update_template.return_value = None
        
        service = TemplateService()
        service.repository = mock_repo
        
        template_id = uuid4()
        user_id = uuid4()
        update_data = WorkoutTemplateUpdate(
            name="Test",
            training_day="Monday"
        )
        
        with pytest.raises(TemplateNotFoundError):
            await service.update_template(template_id, user_id, update_data)
    
    @pytest.mark.asyncio
    async def test_delete_template(self):
        """Test deleting a template."""
        mock_repo = Mock()
        mock_repo.delete_template.return_value = True
        
        service = TemplateService()
        service.repository = mock_repo
        
        template_id = uuid4()
        user_id = uuid4()
        await service.delete_template(template_id, user_id)
        
        mock_repo.delete_template.assert_called_once_with(template_id, user_id)
    
    @pytest.mark.asyncio
    async def test_delete_template_not_found(self):
        """Test deleting a non-existent template raises error."""
        mock_repo = Mock()
        mock_repo.delete_template.return_value = False
        
        service = TemplateService()
        service.repository = mock_repo
        
        template_id = uuid4()
        user_id = uuid4()
        
        with pytest.raises(TemplateNotFoundError):
            await service.delete_template(template_id, user_id)
    
    @pytest.mark.asyncio
    async def test_add_exercise_to_template(self):
        """Test adding an exercise to a template."""
        mock_repo = Mock()
        template_id = uuid4()
        exercise_id = uuid4()
        mock_repo.template_exists.return_value = True
        mock_repo.get_template_exercises.return_value = [
            {"id": "ex-1", "order_index": 0}
        ]
        mock_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "name": "Push Day",
            "exercises": [
                {"id": "ex-1", "order_index": 0},
                {"id": "ex-2", "order_index": 1}
            ]
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.add_exercise_to_template(template_id, user_id, exercise_id)
        
        assert len(result["exercises"]) == 2
        mock_repo.add_exercise_to_template.assert_called_once_with(template_id, exercise_id, 1)
    
    @pytest.mark.asyncio
    async def test_remove_exercise_from_template(self):
        """Test removing an exercise from a template."""
        mock_repo = Mock()
        template_id = uuid4()
        exercise_id = uuid4()
        mock_repo.template_exists.return_value = True
        mock_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "name": "Push Day",
            "exercises": []
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.remove_exercise_from_template(template_id, user_id, exercise_id)
        
        assert len(result["exercises"]) == 0
        mock_repo.remove_exercise_from_template.assert_called_once_with(template_id, exercise_id)
    
    @pytest.mark.asyncio
    async def test_reorder_template_exercises(self):
        """Test reordering exercises in a template."""
        mock_repo = Mock()
        template_id = uuid4()
        exercise_ids = [uuid4(), uuid4(), uuid4()]
        mock_repo.template_exists.return_value = True
        mock_repo.get_template_with_exercises.return_value = {
            "id": str(template_id),
            "name": "Push Day",
            "exercises": [
                {"id": "ex-1", "exercise_id": str(exercise_ids[2]), "order_index": 0},
                {"id": "ex-2", "exercise_id": str(exercise_ids[0]), "order_index": 1},
                {"id": "ex-3", "exercise_id": str(exercise_ids[1]), "order_index": 2}
            ]
        }
        
        service = TemplateService()
        service.repository = mock_repo
        
        user_id = uuid4()
        result = await service.reorder_template_exercises(template_id, user_id, exercise_ids)
        
        assert len(result["exercises"]) == 3
        mock_repo.set_template_exercises.assert_called_once_with(template_id, exercise_ids)
