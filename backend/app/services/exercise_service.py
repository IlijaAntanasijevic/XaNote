"""
Exercise service for managing exercise business logic.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.exercise_repository import ExerciseRepository
from app.models.schemas import ExerciseCreate, ExerciseUpdate
from app.database import get_supabase_client
from app.cache.cache_manager import get_cache


class ExerciseNotFoundError(Exception):
    """Exception raised when an exercise is not found."""
    pass


class ExerciseService:
    """
    Service for handling exercise-related business logic.
    
    Provides:
    - Exercise CRUD operations
    - Search and filtering
    - Exercise deletion with history preservation
    """
    
    def __init__(self, client: Optional[Client] = None, access_token: Optional[str] = None):
        """
        Initialize ExerciseService.
        
        Args:
            client: Optional Supabase client. If not provided, creates one with access_token.
            access_token: Optional JWT access token for RLS-enabled operations.
        """
        if client is None and access_token:
            client = get_supabase_client(access_token)
        self.repository = ExerciseRepository(client)
    
    async def create_exercise(self, user_id: UUID, exercise_data: ExerciseCreate) -> Dict[str, Any]:
        """
        Create a new exercise for a user.
        
        Args:
            user_id: UUID of the user creating the exercise
            exercise_data: Exercise creation data
            
        Returns:
            Dict containing the created exercise
            
        Raises:
            Exception: If the database operation fails
        """
        result = self.repository.create_exercise(user_id, exercise_data.name)
        
        # Invalidate exercise cache
        cache = get_cache()
        cache.invalidate(f"exercises:{user_id}:*")
        
        return result
    
    async def get_exercise(self, exercise_id: UUID, user_id: UUID) -> Dict[str, Any]:
        """
        Retrieve an exercise by its ID.
        
        Args:
            exercise_id: UUID of the exercise
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the exercise
            
        Raises:
            ExerciseNotFoundError: If the exercise is not found
        """
        exercise = self.repository.get_exercise_by_id(exercise_id, user_id)
        
        if not exercise:
            raise ExerciseNotFoundError(f"Exercise with ID {exercise_id} not found")
        
        return exercise
    
    async def get_all_exercises(self, user_id: UUID) -> List[Dict[str, Any]]:
        """
        Retrieve all exercises for a user, sorted alphabetically.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            List of dictionaries containing exercises sorted alphabetically by name
        """
        # Check cache first
        cache = get_cache()
        cache_key = f"exercises:{user_id}:all"
        
        cached_result = cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # Cache miss - fetch from database
        exercises = self.repository.get_all_exercises(user_id, sort_alphabetically=True)
        
        # Store in cache for 5 minutes (300 seconds)
        cache.set(cache_key, exercises, ttl=300)
        
        return exercises
    
    async def update_exercise(
        self, 
        exercise_id: UUID, 
        user_id: UUID, 
        exercise_data: ExerciseUpdate
    ) -> Dict[str, Any]:
        """
        Update an exercise's name.
        
        Args:
            exercise_id: UUID of the exercise to update
            user_id: UUID of the user (for data isolation)
            exercise_data: Exercise update data
            
        Returns:
            Dict containing the updated exercise
            
        Raises:
            ExerciseNotFoundError: If the exercise is not found
        """
        updated_exercise = self.repository.update_exercise(
            exercise_id, 
            user_id, 
            exercise_data.name
        )
        
        if not updated_exercise:
            raise ExerciseNotFoundError(f"Exercise with ID {exercise_id} not found")
        
        # Invalidate exercise cache
        cache = get_cache()
        cache.invalidate(f"exercises:{user_id}:*")
        
        return updated_exercise
    
    async def delete_exercise(self, exercise_id: UUID, user_id: UUID) -> None:
        """
        Delete an exercise from the library.
        
        Note: This removes the exercise from the library but preserves historical
        workout data that references it, as per requirement 2.4.
        
        Args:
            exercise_id: UUID of the exercise to delete
            user_id: UUID of the user (for data isolation)
            
        Raises:
            ExerciseNotFoundError: If the exercise is not found
        """
        deleted = self.repository.delete_exercise(exercise_id, user_id)
        
        if not deleted:
            raise ExerciseNotFoundError(f"Exercise with ID {exercise_id} not found")
        
        # Invalidate exercise cache
        cache = get_cache()
        cache.invalidate(f"exercises:{user_id}:*")
    
    async def search_exercises(self, user_id: UUID, query: str) -> List[Dict[str, Any]]:
        """
        Search for exercises by name (case-insensitive partial match).
        
        Args:
            user_id: UUID of the user
            query: Search query string
            
        Returns:
            List of dictionaries containing matching exercises sorted alphabetically
        """
        if not query or not query.strip():
            # If query is empty, return all exercises
            return self.repository.get_all_exercises(user_id, sort_alphabetically=True)
        
        return self.repository.search_exercises(user_id, query.strip(), sort_alphabetically=True)
