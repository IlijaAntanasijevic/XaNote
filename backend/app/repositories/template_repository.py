"""
Template repository for managing workout template data.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.base import BaseRepository


class TemplateRepository(BaseRepository):
    """
    Repository for workout template-related database operations.
    
    Provides:
    - CRUD operations for workout templates
    - Template-exercise association management
    - Exercise ordering within templates
    - User-specific data isolation
    """
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize the TemplateRepository.
        
        Args:
            client: Optional Supabase client instance
        """
        super().__init__(table_name="workout_templates", client=client)
    
    def create_template(self, user_id: UUID, name: str) -> Dict[str, Any]:
        """
        Create a new workout template for a user.
        
        Args:
            user_id: UUID of the user creating the template
            name: Name of the template
            
        Returns:
            Dict containing the created template
            
        Raises:
            Exception: If the database operation fails
        """
        data = {
            "user_id": str(user_id),
            "name": name.strip()
        }
        return self.create(data)
    
    def get_template_by_id(self, template_id: UUID, user_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve a template by its ID for a specific user.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the template, or None if not found
        """
        return self.get_by_id(template_id, user_id)
    
    def get_all_templates(self, user_id: UUID) -> List[Dict[str, Any]]:
        """
        Retrieve all templates for a user.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            List of dictionaries containing templates
        """
        # Select only required fields for list view (not *)
        # Do not include full exercise details in list view
        query = self.client.table(self.table_name).select("id, name, user_id, created_at, updated_at").eq("user_id", str(user_id))
        response = query.execute()
        return response.data if response.data else []
    
    def update_template(
        self, 
        template_id: UUID, 
        user_id: UUID, 
        name: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Update a template's name.
        
        Args:
            template_id: UUID of the template to update
            user_id: UUID of the user (for data isolation)
            name: New name for the template (optional)
            
        Returns:
            Dict containing the updated template, or None if not found
            
        Raises:
            Exception: If the database operation fails
        """
        data = {}
        if name is not None:
            data["name"] = name.strip()
        
        if not data:
            # No updates provided, just return the existing template
            return self.get_template_by_id(template_id, user_id)
        
        return self.update(template_id, data, user_id)
    
    def delete_template(self, template_id: UUID, user_id: UUID) -> bool:
        """
        Delete a template.
        
        Note: Due to database constraints (ON DELETE CASCADE), this will also
        delete all associated template_exercises records. However, workout sessions
        created from this template will be preserved (template_id set to NULL).
        
        Args:
            template_id: UUID of the template to delete
            user_id: UUID of the user (for data isolation)
            
        Returns:
            True if the template was deleted, False if not found
        """
        return self.delete(template_id, user_id)
    
    def template_exists(self, template_id: UUID, user_id: UUID) -> bool:
        """
        Check if a template exists for a specific user.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            
        Returns:
            True if the template exists, False otherwise
        """
        return self.exists(template_id, user_id)
    
    def count_templates(self, user_id: UUID) -> int:
        """
        Count the number of templates for a user.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            Number of templates
        """
        return self.count(user_id)
    
    # Template-Exercise Association Methods
    
    def add_exercise_to_template(
        self, 
        template_id: UUID, 
        exercise_id: UUID, 
        order_index: int
    ) -> Dict[str, Any]:
        """
        Add an exercise to a template at a specific position.
        
        Args:
            template_id: UUID of the template
            exercise_id: UUID of the exercise to add
            order_index: Position in the template (0-indexed)
            
        Returns:
            Dict containing the created template_exercise record
            
        Raises:
            Exception: If the database operation fails
        """
        data = {
            "template_id": str(template_id),
            "exercise_id": str(exercise_id),
            "order_index": order_index
        }
        
        response = self.client.table("template_exercises").insert(data).execute()
        
        if not response.data:
            raise Exception("Failed to add exercise to template")
        
        return response.data[0]
    
    def get_template_exercises(self, template_id: UUID) -> List[Dict[str, Any]]:
        """
        Retrieve all exercises associated with a template, ordered by order_index.
        
        Args:
            template_id: UUID of the template
            
        Returns:
            List of dictionaries containing template_exercise records with exercise details
        """
        # Join with exercises table to get exercise details
        response = (
            self.client.table("template_exercises")
            .select("*, exercises(*)")
            .eq("template_id", str(template_id))
            .order("order_index")
            .execute()
        )
        
        return response.data if response.data else []
    
    def remove_exercise_from_template(
        self, 
        template_id: UUID, 
        exercise_id: UUID
    ) -> bool:
        """
        Remove an exercise from a template.
        
        Args:
            template_id: UUID of the template
            exercise_id: UUID of the exercise to remove
            
        Returns:
            True if the exercise was removed, False if not found
        """
        response = (
            self.client.table("template_exercises")
            .delete()
            .eq("template_id", str(template_id))
            .eq("exercise_id", str(exercise_id))
            .execute()
        )
        
        return len(response.data) > 0 if response.data else False
    
    def update_exercise_order(
        self, 
        template_id: UUID, 
        exercise_id: UUID, 
        new_order_index: int
    ) -> Optional[Dict[str, Any]]:
        """
        Update the order of an exercise within a template.
        
        Args:
            template_id: UUID of the template
            exercise_id: UUID of the exercise
            new_order_index: New position in the template (0-indexed)
            
        Returns:
            Dict containing the updated template_exercise record, or None if not found
        """
        data = {"order_index": new_order_index}
        
        response = (
            self.client.table("template_exercises")
            .update(data)
            .eq("template_id", str(template_id))
            .eq("exercise_id", str(exercise_id))
            .execute()
        )
        
        if not response.data:
            return None
        
        return response.data[0]
    
    def clear_template_exercises(self, template_id: UUID) -> bool:
        """
        Remove all exercises from a template.
        
        Args:
            template_id: UUID of the template
            
        Returns:
            True if exercises were removed, False otherwise
        """
        response = (
            self.client.table("template_exercises")
            .delete()
            .eq("template_id", str(template_id))
            .execute()
        )
        
        # Returns True even if no exercises were present
        return True
    
    def set_template_exercises(
        self, 
        template_id: UUID, 
        exercise_ids: List[UUID]
    ) -> List[Dict[str, Any]]:
        """
        Set the complete list of exercises for a template, replacing any existing ones.
        Exercises are ordered according to their position in the list.
        
        The new list is written over the old one in one statement and only then is the 
        rest of the old one removed, so a failure never leaves the template empty.
        
        Args:
            template_id: UUID of the template
            exercise_ids: List of exercise UUIDs in the desired order
            
        Returns:
            List of dictionaries containing the created template_exercise records
            
        Raises:
            Exception: If the database operation fails
        """
        if not exercise_ids:
            self.clear_template_exercises(template_id)
            return []
        
        rows = [
            {
                "template_id": str(template_id),
                "exercise_id": str(exercise_id),
                "order_index": idx
            }
            for idx, exercise_id in enumerate(exercise_ids)
        ]
        
        response = (
            self.client.table("template_exercises")
            .upsert(rows, on_conflict="template_id,order_index")
            .execute()
        )
        
        if not response.data:
            raise Exception("Failed to set template exercises")
        
        (
            self.client.table("template_exercises")
            .delete()
            .eq("template_id", str(template_id))
            .gte("order_index", len(exercise_ids))
            .execute()
        )
        
        return response.data
    
    def get_template_with_exercises(self, template_id: UUID, user_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve a template with all its associated exercises.
        
        Args:
            template_id: UUID of the template
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the template with an 'exercises' key containing ordered exercises,
            or None if template not found
        """
        # Get the template
        template = self.get_template_by_id(template_id, user_id)
        
        if not template:
            return None
        
        # Get associated exercises
        exercises = self.get_template_exercises(template_id)
        
        # Add exercises to template dict
        template["exercises"] = exercises
        
        return template
