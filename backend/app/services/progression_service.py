"""
Progression service for managing weight progression logic.
"""
from typing import List, Dict, Any, Optional
from uuid import UUID
from supabase import Client

from app.repositories.set_repository import SetRepository
from app.database import get_supabase_client


class ProgressionService:
    """
    Service for handling weight progression logic.
    
    Provides:
    - Detection of when all sets meet target reps
    - Marking exercises for progression
    - Clearing progression indicators on weight increase
    - Ensuring no progression on incomplete sets
    
    Requirements: 5.1, 5.2, 5.3, 5.4, 5.5
    """
    
    # Default target reps for progression (can be made configurable later)
    DEFAULT_TARGET_REPS = 12
    
    def __init__(self, client: Optional[Client] = None, access_token: Optional[str] = None):
        """
        Initialize ProgressionService.
        
        Args:
            client: Optional Supabase client. If not provided, repositories create one.
            access_token: Optional JWT access token for RLS-enabled operations.
        """
        if client is None and access_token:
            client = get_supabase_client(access_token)
        self.set_repository = SetRepository(client)
        self.client = client or self.set_repository.client
    
    def check_and_mark_progression(
        self,
        session_id: UUID,
        target_reps: int = DEFAULT_TARGET_REPS
    ) -> List[UUID]:
        """
        Check all exercises in a session and mark those that meet progression criteria.
        
        An exercise should be marked for progression when:
        - All sets meet or exceed the target rep count (Requirement 5.1)
        - At least one set exists for the exercise
        
        An exercise should NOT be marked for progression when:
        - Any set fails to meet the target rep count (Requirement 5.4)
        - No sets exist for the exercise
        
        Args:
            session_id: UUID of the session to check
            target_reps: Target rep count for progression (default: 12)
            
        Returns:
            List of session_exercise IDs that were marked for progression
        """
        # Get all session exercises for this session
        query = (
            self.client.table("session_exercises")
            .select("id, exercise_id")
            .eq("session_id", str(session_id))
        )
        response = query.execute()
        
        if not response.data:
            return []
        
        session_exercises = response.data
        marked_for_progression = []
        
        for session_exercise in session_exercises:
            session_exercise_id = UUID(session_exercise["id"])
            
            # Get all sets for this exercise
            sets = self.set_repository.get_sets_by_session_exercise(session_exercise_id)
            
            # Skip if no sets exist
            if not sets:
                continue
            
            # Check if all sets meet or exceed target reps
            all_sets_meet_target = all(
                set_data["reps"] >= target_reps for set_data in sets
            )
            
            if all_sets_meet_target:
                # Mark this exercise for progression (Requirement 5.1, 5.2)
                self._mark_exercise_for_progression(session_exercise_id, True)
                marked_for_progression.append(session_exercise_id)
            else:
                # Ensure progression flag is cleared (Requirement 5.4)
                self._mark_exercise_for_progression(session_exercise_id, False)
        
        return marked_for_progression
    
    def clear_progression_on_weight_increase(
        self,
        session_exercise_id: UUID,
        previous_session_exercise_id: Optional[UUID] = None
    ) -> bool:
        """
        Clear progression indicator when weight is increased for an exercise.
        
        This should be called when:
        - A new session is started and the weight for an exercise is higher than the previous session
        - Weight is increased during an active session
        
        Args:
            session_exercise_id: UUID of the current session exercise
            previous_session_exercise_id: Optional UUID of the previous session exercise to compare weights
            
        Returns:
            True if progression was cleared, False otherwise
            
        Requirement: 5.3
        """
        # If no previous session provided, just clear the flag
        if previous_session_exercise_id is None:
            return self._mark_exercise_for_progression(session_exercise_id, False)
        
        # Get sets from current session
        current_sets = self.set_repository.get_sets_by_session_exercise(session_exercise_id)
        
        # Get sets from previous session
        previous_sets = self.set_repository.get_sets_by_session_exercise(previous_session_exercise_id)
        
        # If either has no sets, nothing to compare
        if not current_sets or not previous_sets:
            return False
        
        # Compare weights (use first set as representative)
        current_weight = float(current_sets[0]["weight"])
        previous_weight = float(previous_sets[0]["weight"])
        
        # If weight increased, clear progression indicator
        if current_weight > previous_weight:
            return self._mark_exercise_for_progression(session_exercise_id, False)
        
        return False
    
    def should_show_progression_indicator(
        self,
        session_exercise_id: UUID
    ) -> bool:
        """
        Check if a session exercise should display a progression indicator.
        
        Args:
            session_exercise_id: UUID of the session exercise
            
        Returns:
            True if progression indicator should be shown, False otherwise
            
        Requirements: 5.2, 5.5
        """
        query = (
            self.client.table("session_exercises")
            .select("needs_progression")
            .eq("id", str(session_exercise_id))
            .single()
        )
        response = query.execute()
        
        if not response.data:
            return False
        
        return response.data.get("needs_progression", False)
    
    def get_exercises_needing_progression(
        self,
        session_id: UUID
    ) -> List[Dict[str, Any]]:
        """
        Get all exercises in a session that are marked for progression.
        
        Args:
            session_id: UUID of the session
            
        Returns:
            List of session exercises with needs_progression=True
            
        Requirement: 5.5
        """
        query = (
            self.client.table("session_exercises")
            .select("*, exercises(*)")
            .eq("session_id", str(session_id))
            .eq("needs_progression", True)
        )
        response = query.execute()
        
        return response.data if response.data else []
    
    def _mark_exercise_for_progression(
        self,
        session_exercise_id: UUID,
        needs_progression: bool
    ) -> bool:
        """
        Internal method to update the needs_progression flag for a session exercise.
        
        Args:
            session_exercise_id: UUID of the session exercise
            needs_progression: Whether the exercise needs progression
            
        Returns:
            True if update was successful, False otherwise
        """
        query = (
            self.client.table("session_exercises")
            .update({"needs_progression": needs_progression})
            .eq("id", str(session_exercise_id))
        )
        response = query.execute()
        
        return bool(response.data)
