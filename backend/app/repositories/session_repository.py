"""
Session repository for managing workout session data.
"""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.base import BaseRepository


class SessionRepository(BaseRepository):
    """
    Repository for workout session-related database operations.
    
    Provides:
    - CRUD operations for workout sessions
    - Session status management (active, completed, cancelled)
    - Query active sessions
    - User-specific data isolation
    """
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize the SessionRepository.
        
        Args:
            client: Optional Supabase client instance
        """
        super().__init__(table_name="workout_sessions", client=client)
    
    def create_session(
        self, 
        user_id: UUID, 
        template_id: UUID,
        started_at: Optional[datetime] = None,
        status: str = "active"
    ) -> Dict[str, Any]:
        """
        Create a new workout session for a user.
        
        Args:
            user_id: UUID of the user creating the session
            template_id: UUID of the template to use for the session
            started_at: Optional start timestamp (defaults to now)
            status: Session status (defaults to "active")
            
        Returns:
            Dict containing the created session
            
        Raises:
            Exception: If the database operation fails
        """
        data = {
            "user_id": str(user_id),
            "template_id": str(template_id),
            "started_at": (started_at or datetime.now(timezone.utc)).isoformat(),
            "status": status
        }
        return self.create(data)
    
    def get_session_by_id(self, session_id: UUID, user_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve a session by its ID for a specific user.
        
        Args:
            session_id: UUID of the session
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the session, or None if not found
        """
        return self.get_by_id(session_id, user_id)
    
    def get_all_sessions(self, user_id: UUID) -> List[Dict[str, Any]]:
        """
        Retrieve all sessions for a user.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            List of dictionaries containing sessions
        """
        return self.get_all(user_id)
    
    def get_sessions_by_status(self, user_id: UUID, status: str) -> List[Dict[str, Any]]:
        """
        Retrieve all sessions for a user with a specific status.
        
        Args:
            user_id: UUID of the user
            status: Session status to filter by ("active", "completed", "cancelled")
            
        Returns:
            List of dictionaries containing sessions with the specified status
        """
        return self.get_all(user_id, filters={"status": status})
    
    def get_active_session(self, user_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve the active session for a user.
        
        Note: There should only be one active session per user at a time.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            Dict containing the active session, or None if no active session exists
        """
        active_sessions = self.get_sessions_by_status(user_id, "active")
        
        if not active_sessions:
            return None
        
        # Return the first active session (there should only be one)
        return active_sessions[0]
    
    def has_active_session(self, user_id: UUID) -> bool:
        """
        Check if a user has an active session.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            True if the user has an active session, False otherwise
        """
        return self.get_active_session(user_id) is not None
    
    def update_session_status(
        self, 
        session_id: UUID, 
        user_id: UUID, 
        status: str,
        completed_at: Optional[datetime] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Update a session's status.
        
        Args:
            session_id: UUID of the session to update
            user_id: UUID of the user (for data isolation)
            status: New status ("active", "completed", "cancelled")
            completed_at: Optional completion timestamp (for completed/cancelled status)
            
        Returns:
            Dict containing the updated session, or None if not found
            
        Raises:
            Exception: If the database operation fails
        """
        data = {"status": status}
        
        if completed_at is not None:
            data["completed_at"] = completed_at.isoformat()
        
        return self.update(session_id, data, user_id)
    
    def complete_session(
        self, 
        session_id: UUID, 
        user_id: UUID,
        completed_at: Optional[datetime] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Mark a session as completed.
        
        Args:
            session_id: UUID of the session to complete
            user_id: UUID of the user (for data isolation)
            completed_at: Optional completion timestamp (defaults to now)
            
        Returns:
            Dict containing the updated session, or None if not found
        """
        completion_time = completed_at or datetime.now(timezone.utc)
        return self.update_session_status(session_id, user_id, "completed", completion_time)
    
    def cancel_session(
        self, 
        session_id: UUID, 
        user_id: UUID,
        cancelled_at: Optional[datetime] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Mark a session as cancelled.
        
        Args:
            session_id: UUID of the session to cancel
            user_id: UUID of the user (for data isolation)
            cancelled_at: Optional cancellation timestamp (defaults to now)
            
        Returns:
            Dict containing the updated session, or None if not found
        """
        cancellation_time = cancelled_at or datetime.now(timezone.utc)
        return self.update_session_status(session_id, user_id, "cancelled", cancellation_time)
    
    def delete_session(self, session_id: UUID, user_id: UUID) -> bool:
        """
        Delete a session.
        
        Note: Due to database constraints (ON DELETE CASCADE), this will also
        delete all associated session_exercises and exercise_sets records.
        
        Args:
            session_id: UUID of the session to delete
            user_id: UUID of the user (for data isolation)
            
        Returns:
            True if the session was deleted, False if not found
        """
        return self.delete(session_id, user_id)
    
    def session_exists(self, session_id: UUID, user_id: UUID) -> bool:
        """
        Check if a session exists for a specific user.
        
        Args:
            session_id: UUID of the session
            user_id: UUID of the user (for data isolation)
            
        Returns:
            True if the session exists, False otherwise
        """
        return self.exists(session_id, user_id)
    
    def count_sessions(self, user_id: UUID, status: Optional[str] = None) -> int:
        """
        Count the number of sessions for a user, optionally filtered by status.
        
        Args:
            user_id: UUID of the user
            status: Optional status filter ("active", "completed", "cancelled")
            
        Returns:
            Number of sessions
        """
        filters = {"status": status} if status else None
        return self.count(user_id, filters)
    
    def get_completed_sessions(
        self, 
        user_id: UUID, 
        order_by_recent: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all completed sessions for a user with template info.
        
        Uses nested select to fetch only required fields in a single query for better performance.
        Returns only summary data without exercise sets.
        
        Args:
            user_id: UUID of the user
            order_by_recent: If True, order by most recent first (default: True)
            
        Returns:
            List of dictionaries containing completed sessions with template info
        """
        # Use nested select with field selection (not *)
        # Return only summary data without exercise sets
        query = (
            self.client.table(self.table_name)
            .select("id, started_at, completed_at, status, template_id, workout_templates(name)")
            .eq("user_id", str(user_id))
            .eq("status", "completed")
        )
        
        if order_by_recent:
            query = query.order("started_at", desc=True)
        else:
            query = query.order("started_at", desc=False)
        
        response = query.execute()
        
        if not response.data:
            return []
        
        # Flatten the template data for easier access
        sessions = []
        for session in response.data:
            # Extract template info if it exists
            if session.get("workout_templates"):
                session["template_name"] = session["workout_templates"].get("name")
                # Remove the nested object to keep response clean
                del session["workout_templates"]
            sessions.append(session)
        
        return sessions
    
    def get_session_with_exercises(
        self, 
        session_id: UUID, 
        user_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve a session with all its associated exercises and sets.
        
        Uses nested select to get session, exercises, and sets in one query.
        Optimized field selection to reduce payload size.
        
        Args:
            session_id: UUID of the session
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the session with 'exercises' key containing ordered exercises,
            or None if session not found
        """
        # Use nested select with optimized field selection
        # Only select required fields from nested objects to reduce payload size
        query = (
            self.client.table(self.table_name)
            .select("*, workout_templates(name), session_exercises(*, exercises(id, name), exercise_sets(id, set_number, weight, reps, session_exercise_id))")
            .eq("id", str(session_id))
            .eq("user_id", str(user_id))
            .single()
        )
        
        try:
            response = query.execute()
        except Exception:
            # Session not found
            return None
        
        if not response.data:
            return None
        
        session = response.data
        
        # Extract template info if available
        if session.get("workout_templates"):
            session["template_name"] = session["workout_templates"].get("name")
            del session["workout_templates"]
        
        # Extract and order exercises
        exercises = session.get("session_exercises", [])
        
        # Sort exercises by order_index
        exercises = sorted(exercises, key=lambda e: e.get("order_index", 0))
        
        # Flatten exercise data for easier frontend access
        for exercise in exercises:
            if exercise.get("exercises"):
                exercise["exercise_name"] = exercise["exercises"].get("name")
        
        # Replace session_exercises with exercises for cleaner response
        session["exercises"] = exercises
        if "session_exercises" in session:
            del session["session_exercises"]
        
        return session
