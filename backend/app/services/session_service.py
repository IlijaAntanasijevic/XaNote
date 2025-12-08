"""
Session service for managing workout session business logic.
"""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.session_repository import SessionRepository
from app.database import get_supabase_client
from app.repositories.template_repository import TemplateRepository
from app.repositories.set_repository import SetRepository
from app.models.schemas import WorkoutSessionCreate, WorkoutSessionUpdate
from app.services.progression_service import ProgressionService


class SessionNotFoundError(Exception):
    """Exception raised when a session is not found."""
    pass


class ActiveSessionExistsError(Exception):
    """Exception raised when trying to start a session while one is already active."""
    pass


class SessionNotActiveError(Exception):
    """Exception raised when trying to perform an action on a non-active session."""
    pass


class SessionService:
    """
    Service for handling workout session-related business logic.
    
    Provides:
    - Session creation from template
    - Session status transitions (active, completed, cancelled)
    - Single active session constraint
    - Session duration calculation
    - Previous session data retrieval
    """
    
    def __init__(self, client: Optional[Client] = None, access_token: Optional[str] = None):
        """
        Initialize SessionService.
        
        Args:
            client: Optional Supabase client. If not provided, repositories create one.
            access_token: Optional JWT access token for RLS-enabled operations.
        """
        if client is None and access_token:
            client = get_supabase_client(access_token)
        self.session_repository = SessionRepository(client)
        self.template_repository = TemplateRepository(client)
        self.set_repository = SetRepository(client)
        self.progression_service = ProgressionService(client)
        self.client = client
    
    async def create_session_from_template(
        self, 
        user_id: UUID, 
        session_data: WorkoutSessionCreate
    ) -> Dict[str, Any]:
        """
        Create a new workout session from a template.
        
        This method:
        1. Checks for existing active sessions (enforces single active session constraint)
        2. Creates the session with status "active"
        3. Copies all exercises from the template to the session
        4. Returns the session with exercises
        
        Args:
            user_id: UUID of the user creating the session
            session_data: Session creation data containing template_id
            
        Returns:
            Dict containing the created session with exercises
            
        Raises:
            ActiveSessionExistsError: If user already has an active session
            Exception: If the template is not found or database operation fails
        """
        # Check for existing active session (Requirement 9.2)
        if self.session_repository.has_active_session(user_id):
            raise ActiveSessionExistsError(
                "Cannot start a new session while an active session exists. "
                "Please complete or cancel the current session first."
            )
        
        # Verify template exists and belongs to user
        template = self.template_repository.get_template_with_exercises(
            session_data.template_id, 
            user_id
        )
        
        if not template:
            raise Exception(f"Template with ID {session_data.template_id} not found")
        
        # Create the session (Requirement 9.1)
        session = self.session_repository.create_session(
            user_id=user_id,
            template_id=session_data.template_id,
            started_at=datetime.now(timezone.utc),
            status="active"
        )
        
        # Copy exercises from template to session (Requirement 4.1)
        session_id = UUID(session["id"])
        template_exercises = template.get("exercises", [])
        
        if template_exercises:
            # Create session_exercises records
            session_exercises_data = []
            for template_exercise in template_exercises:
                exercise_data = {
                    "session_id": str(session_id),
                    "exercise_id": template_exercise["exercise_id"],
                    "order_index": template_exercise["order_index"],
                    "needs_progression": False
                }
                session_exercises_data.append(exercise_data)
            
            # Batch insert session exercises
            if session_exercises_data:
                response = self.session_repository.client.table("session_exercises").insert(
                    session_exercises_data
                ).execute()
                
                if not response.data:
                    raise Exception("Failed to create session exercises")
        
        # Return session with exercises
        return self.session_repository.get_session_with_exercises(session_id, user_id)
    
    async def get_session(self, session_id: UUID, user_id: UUID) -> Dict[str, Any]:
        """
        Retrieve a session by its ID with all exercises and sets.
        
        Args:
            session_id: UUID of the session
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the session with exercises
            
        Raises:
            SessionNotFoundError: If the session is not found
        """
        session = self.session_repository.get_session_with_exercises(session_id, user_id)
        
        if not session:
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        return session
    
    async def get_all_sessions(self, user_id: UUID) -> List[Dict[str, Any]]:
        """
        Retrieve all sessions for a user.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            List of dictionaries containing sessions
        """
        return self.session_repository.get_all_sessions(user_id)
    
    async def get_active_session(self, user_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Retrieve the active session for a user, if one exists.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            Dict containing the active session with exercises, or None if no active session
        """
        active_session = self.session_repository.get_active_session(user_id)
        
        if not active_session:
            return None
        
        # Get full session with exercises
        return self.session_repository.get_session_with_exercises(
            UUID(active_session["id"]), 
            user_id
        )

    async def update_session(
        self, 
        session_id: UUID, 
        user_id: UUID, 
        session_data: WorkoutSessionUpdate
    ) -> Dict[str, Any]:
        """
        Update a session's status or completion time.
        
        Args:
            session_id: UUID of the session to update
            user_id: UUID of the user (for data isolation)
            session_data: Session update data
            
        Returns:
            Dict containing the updated session
            
        Raises:
            SessionNotFoundError: If the session is not found
        """
        # Verify session exists
        session = self.session_repository.get_session_by_id(session_id, user_id)
        
        if not session:
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        # Update status if provided
        if session_data.status:
            updated_session = self.session_repository.update_session_status(
                session_id,
                user_id,
                session_data.status.value,
                session_data.completed_at
            )
        else:
            updated_session = session
        
        return updated_session
    
    async def complete_session(
        self, 
        session_id: UUID, 
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Mark a session as completed.
        
        This method:
        1. Verifies the session exists and is active
        2. Checks and marks exercises for weight progression (Requirements 5.1, 5.2, 5.5)
        3. Sets status to "completed"
        4. Records the completion timestamp
        5. Calculates session duration
        
        Args:
            session_id: UUID of the session to complete
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the completed session with duration
            
        Raises:
            SessionNotFoundError: If the session is not found
            SessionNotActiveError: If the session is not active
        """
        # Verify session exists and is active
        session = self.session_repository.get_session_by_id(session_id, user_id)
        
        if not session:
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        if session.get("status") != "active":
            raise SessionNotActiveError(
                f"Cannot complete session with status '{session.get('status')}'. "
                "Only active sessions can be completed."
            )
        
        # Check and mark exercises for progression before completing (Requirements 5.1, 5.2, 5.5)
        self.progression_service.check_and_mark_progression(session_id)
        
        # Complete the session (Requirements 9.3, 4.5)
        completed_at = datetime.now(timezone.utc)
        completed_session = self.session_repository.complete_session(
            session_id, 
            user_id, 
            completed_at
        )
        
        # Calculate duration
        if completed_session:
            started_at = datetime.fromisoformat(
                completed_session["started_at"].replace("Z", "+00:00")
            )
            duration_seconds = (completed_at - started_at).total_seconds()
            completed_session["duration_seconds"] = int(duration_seconds)
        
        return completed_session
    
    async def cancel_session(
        self, 
        session_id: UUID, 
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Mark a session as cancelled.
        
        This method:
        1. Verifies the session exists and is active
        2. Sets status to "cancelled"
        3. Records the cancellation timestamp
        4. Preserves all saved set data (Requirement 9.4)
        
        Args:
            session_id: UUID of the session to cancel
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing the cancelled session
            
        Raises:
            SessionNotFoundError: If the session is not found
            SessionNotActiveError: If the session is not active
        """
        # Verify session exists and is active
        session = self.session_repository.get_session_by_id(session_id, user_id)
        
        if not session:
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        if session.get("status") != "active":
            raise SessionNotActiveError(
                f"Cannot cancel session with status '{session.get('status')}'. "
                "Only active sessions can be cancelled."
            )
        
        # Cancel the session (Requirement 9.4)
        cancelled_at = datetime.now(timezone.utc)
        cancelled_session = self.session_repository.cancel_session(
            session_id, 
            user_id, 
            cancelled_at
        )
        
        return cancelled_session
    
    async def delete_session(self, session_id: UUID, user_id: UUID) -> None:
        """
        Delete a session.
        
        Note: This will also delete all associated session_exercises and exercise_sets
        due to database CASCADE constraints.
        
        Args:
            session_id: UUID of the session to delete
            user_id: UUID of the user (for data isolation)
            
        Raises:
            SessionNotFoundError: If the session is not found
        """
        deleted = self.session_repository.delete_session(session_id, user_id)
        
        if not deleted:
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
    
    async def get_previous_session_data(
        self, 
        user_id: UUID, 
        exercise_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve the most recent completed session data for a specific exercise.
        
        This method finds the last completed session containing the exercise
        and returns the sets (weight and reps) from that session.
        
        Args:
            user_id: UUID of the user
            exercise_id: UUID of the exercise
            
        Returns:
            Dict containing previous session data with sets, or None if no previous data
            Format: {
                "session_id": UUID,
                "session_date": datetime,
                "sets": [{"weight": Decimal, "reps": int, "set_number": int}, ...]
            }
        """
        # Get completed sessions in reverse chronological order
        completed_sessions = self.session_repository.get_completed_sessions(
            user_id, 
            order_by_recent=True
        )
        
        # Find the most recent session containing this exercise
        for session in completed_sessions:
            session_id = UUID(session["id"])
            
            # Get session exercises
            query = (
                self.session_repository.client.table("session_exercises")
                .select("id")
                .eq("session_id", str(session_id))
                .eq("exercise_id", str(exercise_id))
            )
            response = query.execute()
            
            if response.data and len(response.data) > 0:
                session_exercise_id = UUID(response.data[0]["id"])
                
                # Get sets for this exercise in this session
                sets = self.set_repository.get_sets_by_session_exercise(session_exercise_id)
                
                if sets:
                    return {
                        "session_id": str(session_id),
                        "session_date": session["started_at"],
                        "sets": [
                            {
                                "weight": set_data["weight"],
                                "reps": set_data["reps"],
                                "set_number": set_data["set_number"]
                            }
                            for set_data in sets
                        ]
                    }
        
        # No previous data found
        return None
    
    def _calculate_duration(self, started_at: str, completed_at: str) -> int:
        """
        Calculate session duration in seconds.
        
        Args:
            started_at: ISO format start timestamp
            completed_at: ISO format completion timestamp
            
        Returns:
            Duration in seconds
        """
        start = datetime.fromisoformat(started_at.replace("Z", "+00:00"))
        end = datetime.fromisoformat(completed_at.replace("Z", "+00:00"))
        return int((end - start).total_seconds())
