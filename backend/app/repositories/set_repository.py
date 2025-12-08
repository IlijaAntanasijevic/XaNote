"""
Set repository for managing exercise set data.
"""
from decimal import Decimal
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.base import BaseRepository


class SetRepository(BaseRepository):
    """
    Repository for exercise set-related database operations.
    
    Provides:
    - CRUD operations for exercise sets
    - Set ordering and numbering
    - Query sets by session exercise
    - Automatic set number management
    """
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize the SetRepository.
        
        Args:
            client: Optional Supabase client instance
        """
        super().__init__(table_name="exercise_sets", client=client)
    
    def create_set(
        self,
        session_exercise_id: UUID,
        set_number: int,
        weight: Decimal,
        reps: int
    ) -> Dict[str, Any]:
        """
        Create a new exercise set.
        
        Args:
            session_exercise_id: UUID of the session exercise this set belongs to
            set_number: Set number (1-indexed)
            weight: Weight used for the set
            reps: Number of repetitions performed
            
        Returns:
            Dict containing the created set
            
        Raises:
            Exception: If the database operation fails
        """
        data = {
            "session_exercise_id": str(session_exercise_id),
            "set_number": set_number,
            "weight": float(weight),
            "reps": reps
        }
        return self.create(data)
    
    def get_set_by_id(self, set_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve a set by its ID.
        
        Args:
            set_id: UUID of the set
            
        Returns:
            Dict containing the set, or None if not found
        """
        return self.get_by_id(set_id)
    
    def get_sets_by_session_exercise(
        self,
        session_exercise_id: UUID,
        order_by_set_number: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all sets for a specific session exercise.
        
        Args:
            session_exercise_id: UUID of the session exercise
            order_by_set_number: If True, order by set_number ascending (default: True)
            
        Returns:
            List of dictionaries containing sets in chronological order
        """
        query = (
            self.client.table(self.table_name)
            .select("*")
            .eq("session_exercise_id", str(session_exercise_id))
        )
        
        if order_by_set_number:
            query = query.order("set_number")
        
        response = query.execute()
        return response.data if response.data else []
    
    def get_latest_set(
        self,
        session_exercise_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve the most recent set for a session exercise.
        
        This is useful for getting default values when creating a new set.
        
        Args:
            session_exercise_id: UUID of the session exercise
            
        Returns:
            Dict containing the latest set, or None if no sets exist
        """
        query = (
            self.client.table(self.table_name)
            .select("*")
            .eq("session_exercise_id", str(session_exercise_id))
            .order("set_number", desc=True)
            .limit(1)
        )
        
        response = query.execute()
        
        if not response.data:
            return None
        
        return response.data[0]
    
    def get_next_set_number(self, session_exercise_id: UUID) -> int:
        """
        Get the next set number for a session exercise.
        
        Args:
            session_exercise_id: UUID of the session exercise
            
        Returns:
            Next set number (1 if no sets exist, otherwise max + 1)
        """
        latest_set = self.get_latest_set(session_exercise_id)
        
        if not latest_set:
            return 1
        
        return latest_set["set_number"] + 1
    
    def update_set(
        self,
        set_id: UUID,
        weight: Optional[Decimal] = None,
        reps: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Update a set's weight and/or reps.
        
        Args:
            set_id: UUID of the set to update
            weight: Optional new weight value
            reps: Optional new reps value
            
        Returns:
            Dict containing the updated set, or None if not found
            
        Raises:
            Exception: If the database operation fails
        """
        data = {}
        
        if weight is not None:
            data["weight"] = float(weight)
        
        if reps is not None:
            data["reps"] = reps
        
        if not data:
            # No updates provided, just return the current set
            return self.get_set_by_id(set_id)
        
        return self.update(set_id, data)
    
    def delete_set(self, set_id: UUID) -> bool:
        """
        Delete a set.
        
        Args:
            set_id: UUID of the set to delete
            
        Returns:
            True if the set was deleted, False if not found
        """
        return self.delete(set_id)
    
    def reorder_sets(
        self,
        session_exercise_id: UUID,
        set_id_order: List[UUID]
    ) -> List[Dict[str, Any]]:
        """
        Reorder sets for a session exercise.
        
        Updates the set_number for each set based on the provided order.
        
        Args:
            session_exercise_id: UUID of the session exercise
            set_id_order: List of set IDs in the desired order
            
        Returns:
            List of updated sets in the new order
            
        Raises:
            Exception: If any database operation fails
        """
        updated_sets = []
        
        for index, set_id in enumerate(set_id_order, start=1):
            # Update each set's set_number
            updated_set = self.update(set_id, {"set_number": index})
            
            if updated_set:
                updated_sets.append(updated_set)
        
        return updated_sets
    
    def count_sets(self, session_exercise_id: UUID) -> int:
        """
        Count the number of sets for a session exercise.
        
        Args:
            session_exercise_id: UUID of the session exercise
            
        Returns:
            Number of sets
        """
        return self.count(filters={"session_exercise_id": str(session_exercise_id)})
    
    def set_exists(self, set_id: UUID) -> bool:
        """
        Check if a set exists.
        
        Args:
            set_id: UUID of the set
            
        Returns:
            True if the set exists, False otherwise
        """
        return self.exists(set_id)
    
    def delete_all_sets_for_session_exercise(
        self,
        session_exercise_id: UUID
    ) -> int:
        """
        Delete all sets for a session exercise.
        
        Args:
            session_exercise_id: UUID of the session exercise
            
        Returns:
            Number of sets deleted
        """
        query = (
            self.client.table(self.table_name)
            .delete()
            .eq("session_exercise_id", str(session_exercise_id))
        )
        
        response = query.execute()
        return len(response.data) if response.data else 0
