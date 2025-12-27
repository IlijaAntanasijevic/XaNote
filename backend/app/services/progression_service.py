"""
Progression service for managing weight progression logic.
"""
from typing import List, Dict, Any, Optional
from uuid import UUID
from decimal import Decimal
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
    
    def flag_exercise_for_progression(
        self,
        session_exercise_id: UUID,
        suggested_weight: Optional[float] = None,
        progression_reason: Optional[str] = None
    ) -> bool:
        """
        Flag an exercise for progression with optional weight suggestion and reason.
        
        Args:
            session_exercise_id: UUID of the session exercise to flag
            suggested_weight: Optional suggested weight for next session
            progression_reason: Optional reason for the progression
            
        Returns:
            True if flagging was successful, False otherwise
            
        Requirement: 3.3
        """
        update_data = {"needs_progression": True}
        
        if suggested_weight is not None:
            update_data["suggested_weight"] = suggested_weight
        
        if progression_reason is not None:
            update_data["progression_reason"] = progression_reason
        
        query = (
            self.client.table("session_exercises")
            .update(update_data)
            .eq("id", str(session_exercise_id))
        )
        response = query.execute()
        
        return bool(response.data)
    
    def get_weight_suggestion(
        self,
        exercise_id: UUID,
        user_id: UUID,
        current_weight: Optional[float] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get intelligent weight suggestion for an exercise based on previous performance.
        
        Args:
            exercise_id: UUID of the exercise
            user_id: UUID of the user
            current_weight: Optional current weight to base suggestion on
            
        Returns:
            Dict with suggested weight and reason, or None if no suggestion available
            Format: {
                "suggested_weight": float,
                "reason": str,
                "previous_weight": float
            }
            
        Requirement: 3.3
        """
        # Get the most recent completed session with this exercise
        query = (
            self.client.table("workout_sessions")
            .select("id, session_exercises!inner(id, exercise_sets(weight, reps))")
            .eq("user_id", str(user_id))
            .eq("status", "completed")
            .eq("session_exercises.exercise_id", str(exercise_id))
            .order("completed_at", desc=True)
            .limit(1)
        )
        response = query.execute()
        
        if not response.data or not response.data[0].get("session_exercises"):
            return None
        
        session_exercise = response.data[0]["session_exercises"][0]
        sets = session_exercise.get("exercise_sets", [])
        
        if not sets:
            return None
        
        # Get the weight from the first set (assuming consistent weight across sets)
        previous_weight = float(sets[0]["weight"])
        
        # Use current weight if provided, otherwise use previous weight
        base_weight = current_weight if current_weight is not None else previous_weight
        
        # Simple progression algorithm: increase by 2.5kg/5lbs or 5% whichever is smaller
        weight_increase_fixed = 2.5  # kg
        weight_increase_percentage = 0.05  # 5%
        
        percentage_increase = base_weight * weight_increase_percentage
        suggested_increase = min(weight_increase_fixed, percentage_increase)
        
        suggested_weight = base_weight + suggested_increase
        
        return {
            "suggested_weight": round(suggested_weight, 2),
            "reason": f"Increase from {base_weight}kg based on previous performance",
            "previous_weight": previous_weight
        }
    
    def apply_progression_flags(self, session_id: UUID) -> Dict[str, Any]:
        """
        Apply progression flags to exercises when a session is completed.
        
        This method processes all exercises in the session and applies appropriate
        progression flags based on performance criteria.
        
        Args:
            session_id: UUID of the session being completed
            
        Returns:
            Dict with summary of progression actions taken
            Format: {
                "exercises_flagged": int,
                "flagged_exercise_ids": List[UUID],
                "total_exercises": int
            }
            
        Requirement: 3.3
        """
        # Get all session exercises
        query = (
            self.client.table("session_exercises")
            .select("id, exercise_id")
            .eq("session_id", str(session_id))
        )
        response = query.execute()
        
        if not response.data:
            return {
                "exercises_flagged": 0,
                "flagged_exercise_ids": [],
                "total_exercises": 0
            }
        
        session_exercises = response.data
        flagged_exercises = []
        
        for session_exercise in session_exercises:
            session_exercise_id = UUID(session_exercise["id"])
            exercise_id = UUID(session_exercise["exercise_id"])
            
            # Get sets for this exercise
            sets = self.set_repository.get_sets_by_session_exercise(session_exercise_id)
            
            if not sets:
                continue
            
            # Check if all sets meet progression criteria (12+ reps)
            all_sets_meet_target = all(
                set_data["reps"] >= self.DEFAULT_TARGET_REPS for set_data in sets
            )
            
            if all_sets_meet_target:
                # Get current weight from first set
                current_weight = float(sets[0]["weight"])
                
                # Get weight suggestion
                # Note: We need user_id, but it's not directly available here
                # For now, we'll use a simple progression without user context
                suggested_weight = current_weight + 2.5  # Simple 2.5kg increase
                reason = f"Completed all sets with {self.DEFAULT_TARGET_REPS}+ reps"
                
                # Flag the exercise
                if self.flag_exercise_for_progression(
                    session_exercise_id,
                    suggested_weight,
                    reason
                ):
                    flagged_exercises.append(session_exercise_id)
        
        return {
            "exercises_flagged": len(flagged_exercises),
            "flagged_exercise_ids": flagged_exercises,
            "total_exercises": len(session_exercises)
        }
    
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
