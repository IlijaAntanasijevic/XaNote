"""
Template service for managing workout template business logic.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.template_repository import TemplateRepository
from app.database import get_supabase_client
from app.models.schemas import WorkoutTemplateCreate, WorkoutTemplateUpdate
from app.cache.cache_manager import get_cache


class TemplateNotFoundError(Exception):
    """Exception raised when a template is not found."""
    pass


class TemplateService:
    """
    Service for handling workout template-related business logic.
    
    Provides:
    - Template CRUD operations
    - Exercise associations and ordering
    - Historical session preservation
    """
    
    def __init__(self, client: Optional[Client] = None, access_token: Optional[str] = None):
        """
        Initialize TemplateService.
        
        Args:
            client: Optional Supabase client. If not provided, repository creates one.
            access_token: Optional JWT access token for RLS-enabled operations.
        """
        if client is None and access_token:
            client = get_supabase_client(access_token)
        self.repository = TemplateRepository(client)
    
    async def create_template(
        self, 
        user_id: UUID, 
        template_data: WorkoutTemplateCreate,
        exercise_ids: Optional[List[UUID]] = None
    ) -> Dict[str, Any]:
        """
        Create a new workout template for a user.
        
        Args:
            user_id: UUID of the user creating the template
            template_data: Template creation data (name)
            exercise_ids: Optional list of exercise UUIDs to add to template in order
            
        Returns:
            Dict containing the created template with exercises
            
        Raises:
            Exception: If the database operation fails
        """
        # Create the template
        template = self.repository.create_template(
            user_id, 
            template_data.name
        )
        
        # Add exercises if provided
        if exercise_ids:
            try:
                self.repository.set_template_exercises(
                    UUID(template["id"]), 
                    exercise_ids
                )
            except Exception:
                # Otherwise trying again would leave an empty template next to the new one
                self.repository.delete_template(UUID(template["id"]), user_id)
                raise
            # Fetch the template with exercises
            template = self.repository.get_template_with_exercises(
                UUID(template["id"]), 
                user_id
            )
        else:
            template["exercises"] = []
        
        # Invalidate template cache
        cache = get_cache()
        cache.invalidate(f"templates:{user_id}:*")
        
        return template
    
    async def get_template(self, template_id: UUID, user_id: UUID) -> Dict[str, Any]:
        """
        Retrieve a template by its ID with all associated exercises.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the template with exercises
            
        Raises:
            TemplateNotFoundError: If the template is not found
        """
        template = self.repository.get_template_with_exercises(template_id, user_id)
        
        if not template:
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")
        
        return template
    
    async def get_all_templates(self, user_id: UUID) -> List[Dict[str, Any]]:
        """
        Retrieve all templates for a user.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            List of dictionaries containing templates
        """
        # Check cache first
        cache = get_cache()
        cache_key = f"templates:{user_id}:all"
        
        cached_result = cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # Cache miss - fetch from database
        templates = self.repository.get_all_templates(user_id)
        
        # Store in cache for 5 minutes (300 seconds)
        cache.set(cache_key, templates, ttl=300)
        
        return templates
    
    async def update_template(
        self, 
        template_id: UUID, 
        user_id: UUID, 
        template_data: WorkoutTemplateUpdate,
        exercise_ids: Optional[List[UUID]] = None
    ) -> Dict[str, Any]:
        """
        Update a template's name and/or exercises.
        
        This method ensures historical session preservation by only updating
        the template itself, not affecting any workout sessions created from it.
        
        Args:
            template_id: UUID of the template to update
            user_id: UUID of the user (for data isolation)
            template_data: Template update data (name)
            exercise_ids: Optional list of exercise UUIDs to replace current exercises
            
        Returns:
            Dict containing the updated template with exercises
            
        Raises:
            TemplateNotFoundError: If the template is not found
        """
        # Update template basic info
        updated_template = self.repository.update_template(
            template_id,
            user_id,
            template_data.name
        )
        
        if not updated_template:
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")
        
        # Update exercises if provided
        if exercise_ids is not None:
            self.repository.set_template_exercises(template_id, exercise_ids)
        
        # Fetch the complete template with exercises
        template = self.repository.get_template_with_exercises(template_id, user_id)
        
        # Invalidate template cache
        cache = get_cache()
        cache.invalidate(f"templates:{user_id}:*")
        
        return template
    
    async def delete_template(self, template_id: UUID, user_id: UUID) -> None:
        """
        Delete a template from the library.
        
        Note: This removes the template but preserves historical workout sessions
        created from it, as per requirements 3.4 and 3.5. The database schema
        uses ON DELETE SET NULL for the template_id foreign key in workout_sessions.
        
        Args:
            template_id: UUID of the template to delete
            user_id: UUID of the user (for data isolation)
            
        Raises:
            TemplateNotFoundError: If the template is not found
        """
        deleted = self.repository.delete_template(template_id, user_id)
        
        if not deleted:
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")
        
        # Invalidate template cache
        cache = get_cache()
        cache.invalidate(f"templates:{user_id}:*")
    
    async def add_exercise_to_template(
        self, 
        template_id: UUID, 
        user_id: UUID,
        exercise_id: UUID
    ) -> Dict[str, Any]:
        """
        Add an exercise to a template at the end of the current list.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            exercise_id: UUID of the exercise to add
            
        Returns:
            Dict containing the updated template with exercises
            
        Raises:
            TemplateNotFoundError: If the template is not found
        """
        # Verify template exists and belongs to user
        if not self.repository.template_exists(template_id, user_id):
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")
        
        # Get current exercises to determine next order index
        current_exercises = self.repository.get_template_exercises(template_id)
        next_order = len(current_exercises)
        
        # Add the exercise
        self.repository.add_exercise_to_template(template_id, exercise_id, next_order)
        
        # Invalidate template cache
        cache = get_cache()
        cache.invalidate(f"templates:{user_id}:*")
        
        # Return updated template
        return self.repository.get_template_with_exercises(template_id, user_id)
    
    async def remove_exercise_from_template(
        self, 
        template_id: UUID, 
        user_id: UUID,
        exercise_id: UUID
    ) -> Dict[str, Any]:
        """
        Remove an exercise from a template.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            exercise_id: UUID of the exercise to remove
            
        Returns:
            Dict containing the updated template with exercises
            
        Raises:
            TemplateNotFoundError: If the template is not found
        """
        # Verify template exists and belongs to user
        if not self.repository.template_exists(template_id, user_id):
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")
        
        # Remove the exercise
        self.repository.remove_exercise_from_template(template_id, exercise_id)
        
        # Invalidate template cache
        cache = get_cache()
        cache.invalidate(f"templates:{user_id}:*")
        
        # Return updated template
        return self.repository.get_template_with_exercises(template_id, user_id)
    
    async def reorder_template_exercises(
        self, 
        template_id: UUID, 
        user_id: UUID,
        exercise_ids: List[UUID]
    ) -> Dict[str, Any]:
        """
        Reorder exercises in a template.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            exercise_ids: List of exercise UUIDs in the desired order
            
        Returns:
            Dict containing the updated template with exercises
            
        Raises:
            TemplateNotFoundError: If the template is not found
        """
        # Verify template exists and belongs to user
        if not self.repository.template_exists(template_id, user_id):
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")
        
        # Set the new exercise order
        self.repository.set_template_exercises(template_id, exercise_ids)
        
        # Invalidate template cache
        cache = get_cache()
        cache.invalidate(f"templates:{user_id}:*")
        
        # Return updated template
        return self.repository.get_template_with_exercises(template_id, user_id)
