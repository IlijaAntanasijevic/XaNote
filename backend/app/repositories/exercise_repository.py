"""
Exercise repository for managing exercise data.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.base import BaseRepository


class ExerciseRepository(BaseRepository):
    """
    Repository for exercise-related database operations.
    
    Provides:
    - CRUD operations for exercises
    - Search functionality by name
    - Alphabetical sorting
    - User-specific data isolation
    """
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize the ExerciseRepository.
        
        Args:
            client: Optional Supabase client instance
        """
        super().__init__(table_name="exercises", client=client)
    
    def create_exercise(self, user_id: UUID, name: str) -> Dict[str, Any]:
        """
        Create a new exercise for a user.
        
        Args:
            user_id: UUID of the user creating the exercise
            name: Name of the exercise
            
        Returns:
            Dict containing the created exercise
            
        Raises:
            Exception: If the database operation fails
        """
        data = {
            "user_id": str(user_id),
            "name": name.strip()
        }
        return self.create(data)
    
    def get_exercise_by_id(self, exercise_id: UUID, user_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve an exercise by its ID for a specific user.
        
        Args:
            exercise_id: UUID of the exercise
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the exercise, or None if not found
        """
        return self.get_by_id(exercise_id, user_id)
    
    def get_all_exercises(self, user_id: UUID, sort_alphabetically: bool = True) -> List[Dict[str, Any]]:
        """
        Retrieve all exercises for a user.
        
        Args:
            user_id: UUID of the user
            sort_alphabetically: If True, sort exercises alphabetically by name (default: True)
            
        Returns:
            List of dictionaries containing exercises
        """
        if sort_alphabetically:
            # Use Supabase's order method for alphabetical sorting
            # Select only required fields for list view (not *)
            query = self.client.table(self.table_name).select("id, name, user_id, created_at, updated_at").eq("user_id", str(user_id)).order("name")
            response = query.execute()
            return response.data if response.data else []
        else:
            # For non-sorted queries, also use field selection
            query = self.client.table(self.table_name).select("id, name, user_id, created_at, updated_at").eq("user_id", str(user_id))
            response = query.execute()
            return response.data if response.data else []
    
    def update_exercise(self, exercise_id: UUID, user_id: UUID, name: str) -> Optional[Dict[str, Any]]:
        """
        Update an exercise's name.
        
        Args:
            exercise_id: UUID of the exercise to update
            user_id: UUID of the user (for data isolation)
            name: New name for the exercise
            
        Returns:
            Dict containing the updated exercise, or None if not found
            
        Raises:
            Exception: If the database operation fails
        """
        data = {
            "name": name.strip()
        }
        return self.update(exercise_id, data, user_id)
    
    def delete_exercise(self, exercise_id: UUID, user_id: UUID) -> bool:
        """
        Delete an exercise.
        
        Note: Due to database constraints, this will remove the exercise from the library
        but historical workout data referencing it will be preserved (ON DELETE CASCADE
        only applies to the exercises table, not to session_exercises which uses
        ON DELETE CASCADE to preserve historical data).
        
        Args:
            exercise_id: UUID of the exercise to delete
            user_id: UUID of the user (for data isolation)
            
        Returns:
            True if the exercise was deleted, False if not found
        """
        return self.delete(exercise_id, user_id)
    
    def search_exercises(self, user_id: UUID, query: str, sort_alphabetically: bool = True) -> List[Dict[str, Any]]:
        """
        Search for exercises by name (case-insensitive partial match).
        
        Args:
            user_id: UUID of the user
            query: Search query string
            sort_alphabetically: If True, sort results alphabetically by name (default: True)
            
        Returns:
            List of dictionaries containing matching exercises
        """
        # Use Supabase's ilike for case-insensitive pattern matching
        search_pattern = f"%{query}%"
        
        db_query = (
            self.client.table(self.table_name)
            .select("*")
            .eq("user_id", str(user_id))
            .ilike("name", search_pattern)
        )
        
        if sort_alphabetically:
            db_query = db_query.order("name")
        
        response = db_query.execute()
        return response.data if response.data else []
    
    def exercise_exists(self, exercise_id: UUID, user_id: UUID) -> bool:
        """
        Check if an exercise exists for a specific user.
        
        Args:
            exercise_id: UUID of the exercise
            user_id: UUID of the user (for data isolation)
            
        Returns:
            True if the exercise exists, False otherwise
        """
        return self.exists(exercise_id, user_id)
    
    def count_exercises(self, user_id: UUID) -> int:
        """
        Count the number of exercises for a user.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            Number of exercises
        """
        return self.count(user_id)
