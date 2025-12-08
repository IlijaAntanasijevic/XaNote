"""
Set service for managing exercise set business logic.
"""
from decimal import Decimal
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.set_repository import SetRepository
from app.database import get_supabase_client
from app.repositories.session_repository import SessionRepository


class SetNotFoundError(Exception):
    """Exception raised when a set is not found."""
    pass


class SessionExerciseNotFoundError(Exception):
    """Exception raised when a session exercise is not found."""
    pass


class SetService:
    """
    Service for handling exercise set-related business logic.
    
    Provides:
    - Set CRUD operations
    - Set creation with default values from previous set
    - Set reordering
    - Chronological ordering
    
    Requirements: 4.3, 10.1, 10.2, 10.3, 10.4, 10.5
    """
    
    def __init__(self, client: Optional[Client] = None, access_token: Optional[str] = None):
        """
        Initialize SetService.
        
        Args:
            client: Optional Supabase client. If not provided, repositories create one.
            access_token: Optional JWT access token for RLS-enabled operations.
        """
        if client is None and access_token:
            client = get_supabase_client(access_token)
        self.set_repository = SetRepository(client)
        self.session_repository = SessionRepository(client)
        self.client = client or self.set_repository.client
    
    async def create_set(
        self,
        session_exercise_id: UUID,
        weight: Optional[Decimal] = None,
        reps: Optional[int] = None,
        user_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """
        Create a new exercise set.
        
        If weight and reps are not provided, they will be populated with values
        from the most recent set for this exercise (Requirement 10.1).
        
        Args:
            session_exercise_id: UUID of the session exercise this set belongs to
            weight: Optional weight for the set
            reps: Optional number of reps for the set
            user_id: Optional user ID for authorization check
            
        Returns:
            Dict containing the created set
            
        Raises:
            SessionExerciseNotFoundError: If the session exercise is not found
            Exception: If the database operation fails
        """
        # Verify session exercise exists
        if not self._session_exercise_exists(session_exercise_id):
            raise SessionExerciseNotFoundError(
                f"Session exercise with ID {session_exercise_id} not found"
            )
        
        # If weight or reps not provided, get defaults from previous set (Requirement 10.1)
        if weight is None or reps is None:
            latest_set = self.set_repository.get_latest_set(session_exercise_id)
            
            if latest_set:
                if weight is None:
                    weight = Decimal(str(latest_set["weight"]))
                if reps is None:
                    reps = latest_set["reps"]
            else:
                # No previous set, use defaults
                if weight is None:
                    weight = Decimal("0.0")
                if reps is None:
                    reps = 0
        
        # Get next set number
        set_number = self.set_repository.get_next_set_number(session_exercise_id)
        
        # Create the set (Requirement 4.3)
        created_set = self.set_repository.create_set(
            session_exercise_id=session_exercise_id,
            set_number=set_number,
            weight=weight,
            reps=reps
        )
        
        return created_set
    
    async def get_set(self, set_id: UUID, user_id: Optional[UUID] = None) -> Dict[str, Any]:
        """
        Retrieve a set by its ID.
        
        Args:
            set_id: UUID of the set
            user_id: Optional user ID for authorization check
            
        Returns:
            Dict containing the set
            
        Raises:
            SetNotFoundError: If the set is not found
        """
        set_data = self.set_repository.get_set_by_id(set_id)
        
        if not set_data:
            raise SetNotFoundError(f"Set with ID {set_id} not found")
        
        return set_data
    
    async def get_sets_for_session_exercise(
        self,
        session_exercise_id: UUID,
        user_id: Optional[UUID] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all sets for a session exercise in chronological order.
        
        Sets are ordered by set_number ascending (Requirement 10.5).
        
        Args:
            session_exercise_id: UUID of the session exercise
            user_id: Optional user ID for authorization check
            
        Returns:
            List of dictionaries containing sets in chronological order
        """
        # Get sets ordered by set_number (chronological order - Requirement 10.5)
        sets = self.set_repository.get_sets_by_session_exercise(
            session_exercise_id,
            order_by_set_number=True
        )
        
        return sets
    
    async def update_set(
        self,
        set_id: UUID,
        weight: Optional[Decimal] = None,
        reps: Optional[int] = None,
        user_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """
        Update a set's weight and/or reps.
        
        Changes are persisted immediately (Requirement 10.2).
        
        Args:
            set_id: UUID of the set to update
            weight: Optional new weight value
            reps: Optional new reps value
            user_id: Optional user ID for authorization check
            
        Returns:
            Dict containing the updated set
            
        Raises:
            SetNotFoundError: If the set is not found
            Exception: If the database operation fails
        """
        # Verify set exists
        existing_set = self.set_repository.get_set_by_id(set_id)
        
        if not existing_set:
            raise SetNotFoundError(f"Set with ID {set_id} not found")
        
        # Update the set (Requirement 10.2)
        updated_set = self.set_repository.update_set(
            set_id=set_id,
            weight=weight,
            reps=reps
        )
        
        return updated_set
    
    async def delete_set(
        self,
        set_id: UUID,
        user_id: Optional[UUID] = None
    ) -> None:
        """
        Delete a set.
        
        The set is removed from the database (Requirement 10.3).
        
        Args:
            set_id: UUID of the set to delete
            user_id: Optional user ID for authorization check
            
        Raises:
            SetNotFoundError: If the set is not found
        """
        # Verify set exists
        existing_set = self.set_repository.get_set_by_id(set_id)
        
        if not existing_set:
            raise SetNotFoundError(f"Set with ID {set_id} not found")
        
        # Delete the set (Requirement 10.3)
        deleted = self.set_repository.delete_set(set_id)
        
        if not deleted:
            raise SetNotFoundError(f"Failed to delete set with ID {set_id}")
    
    async def reorder_sets(
        self,
        session_exercise_id: UUID,
        set_id_order: List[UUID],
        user_id: Optional[UUID] = None
    ) -> List[Dict[str, Any]]:
        """
        Reorder sets for a session exercise.
        
        Updates the set_number for each set based on the provided order,
        preserving all weight and rep data (Requirement 10.4).
        
        Args:
            session_exercise_id: UUID of the session exercise
            set_id_order: List of set IDs in the desired order
            user_id: Optional user ID for authorization check
            
        Returns:
            List of updated sets in the new order
            
        Raises:
            SessionExerciseNotFoundError: If the session exercise is not found
            Exception: If any database operation fails
        """
        # Verify session exercise exists
        if not self._session_exercise_exists(session_exercise_id):
            raise SessionExerciseNotFoundError(
                f"Session exercise with ID {session_exercise_id} not found"
            )
        
        # Reorder the sets (Requirement 10.4)
        updated_sets = self.set_repository.reorder_sets(
            session_exercise_id=session_exercise_id,
            set_id_order=set_id_order
        )
        
        return updated_sets
    
    def _session_exercise_exists(self, session_exercise_id: UUID) -> bool:
        """
        Check if a session exercise exists.
        
        Args:
            session_exercise_id: UUID of the session exercise
            
        Returns:
            True if the session exercise exists, False otherwise
        """
        query = (
            self.client.table("session_exercises")
            .select("id")
            .eq("id", str(session_exercise_id))
        )
        
        response = query.execute()
        return response.data and len(response.data) > 0
