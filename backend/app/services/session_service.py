"""
Session service for managing workout session business logic.
"""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from uuid import UUID
import logging
from supabase import Client

from app.repositories.session_repository import SessionRepository
from app.database import get_supabase_client
from app.repositories.template_repository import TemplateRepository
from app.repositories.exercise_repository import ExerciseRepository
from app.models.schemas import SessionExerciseAdd, SessionExerciseEdit, WorkoutSessionCreate, WorkoutSessionUpdate
from app.services.exercise_service import ExerciseNotFoundError
from app.services.progression_service import ProgressionService
from app.services.set_service import SessionExerciseNotFoundError
from app.services.template_service import TemplateNotFoundError

logger = logging.getLogger(__name__)


class SessionNotFoundError(Exception):
    """Exception raised when a session is not found."""
    pass


class ActiveSessionExistsError(Exception):
    """Exception raised when trying to start a session while one is already active."""
    pass


class SessionNotActiveError(Exception):
    """Exception raised when trying to perform an action on a non-active session."""
    pass


class SessionExerciseConflictError(Exception):
    """Exception raised when an exercise in a session can't be replaced."""
    pass


class SessionService:
    """
    Service for handling workout session-related business logic.
    
    Provides:
    - Session creation from template
    - Session status transitions (active, completed, cancelled)
    - Single active session constraint
    - Session duration calculation
    - Last sets of each exercise in the active session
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
        self.exercise_repository = ExerciseRepository(client)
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
        
        # Same shape as when the workout is reopened
        return await self.get_active_session(user_id)
    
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
            Dict containing the active session with exercises, or None if no active session.
            Each exercise has 'last_sets' from its last completed session, in any template;
            the key is missing when they could not be loaded.
            The session and its exercises have 'last_note' from the last completed session 
            of the same template, if there is one.
        """
        session = self.session_repository.get_active_session_with_exercises(user_id)
        
        if session and session["exercises"]:
            try:
                last_sets = self.session_repository.get_last_sets(
                    user_id, 
                    [exercise["exercise_id"] for exercise in session["exercises"]]
                )
                for exercise in session["exercises"]:
                    exercise["last_sets"] = last_sets.get(exercise["exercise_id"], [])
            except Exception as e:
                # The workout works without them, only the suggestions are missing
                logger.error(f"Failed to load last sets for user {user_id}: {str(e)}")
        
        if session and session.get("template_id"):
            try:
                last = self.session_repository.get_last_notes(user_id, session["template_id"])
                if last:
                    session["last_note"] = last["notes"]
                    notes = {e["exercise_id"]: e["notes"] for e in last["session_exercises"]}
                    for exercise in session["exercises"]:
                        exercise["last_note"] = notes.get(exercise["exercise_id"])
            except Exception as e:
                # The workout works without them too
                logger.error(f"Failed to load last notes for user {user_id}: {str(e)}")
        
        return session

    async def update_session(
        self, 
        session_id: UUID, 
        user_id: UUID, 
        session_data: WorkoutSessionUpdate
    ) -> Dict[str, Any]:
        """
        Update a session's status, completion time, note or template.
        
        Args:
            session_id: UUID of the session to update
            user_id: UUID of the user (for data isolation)
            session_data: Session update data
            
        Returns:
            Dict containing the updated session
            
        Raises:
            SessionNotFoundError: If the session is not found
            TemplateNotFoundError: If the template is not the user's
        """
        # Verify session exists
        session = self.session_repository.get_session_by_id(session_id, user_id)
        
        if not session:
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        # The database only checks who owns the session, not who owns the template
        if session_data.template_id and not self.template_repository.template_exists(
            session_data.template_id, 
            user_id
        ):
            raise TemplateNotFoundError(f"Template with ID {session_data.template_id} not found")
        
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
        
        # A note that is not sent stays as it is, an empty one is removed
        if session_data.notes is not None:
            updated_session = self.session_repository.update(
                session_id, 
                {"notes": session_data.notes.strip() or None}, 
                user_id
            )
        
        if session_data.template_id:
            updated_session = self.session_repository.update(
                session_id, 
                {"template_id": str(session_data.template_id)}, 
                user_id
            )
        
        return updated_session
    
    async def add_session_exercise(
        self, 
        session_id: UUID, 
        user_id: UUID, 
        exercise_data: SessionExerciseAdd
    ) -> Dict[str, Any]:
        """
        Add an exercise to the active session.
        
        An exercise that is already in the session is returned as it is, so a retry 
        after a lost connection does not add it twice.
        
        Args:
            session_id: UUID of the session
            user_id: UUID of the user (for data isolation)
            exercise_data: Exercise to add and its place
            
        Returns:
            Dict containing the session exercise, in the same shape as in get_active_session
            
        Raises:
            SessionNotFoundError: If the session is not found
            SessionNotActiveError: If the session is not active
            ExerciseNotFoundError: If the exercise is not the user's
            SessionExerciseNotFoundError: If the exercise it goes after is not in that session
        """
        exercises = self._get_active_exercises(session_id, user_id)
        exercise_id = str(exercise_data.exercise_id)
        
        if not any(e["exercise_id"] == exercise_id for e in exercises):
            self._check_exercise_owner(exercise_data.exercise_id, user_id)
            
            position = len(exercises)
            if exercise_data.after_id:
                after = self._find_session_exercise(exercises, exercise_data.after_id)
                position = exercises.index(after) + 1
            
            self.session_repository.insert_session_exercise(
                session_id, 
                exercise_data.exercise_id, 
                exercises[position - 1]["order_index"] + 1 if exercises else 0, 
                exercises[position:]
            )
        
        session = await self.get_active_session(user_id)
        return next(e for e in session["exercises"] if e["exercise_id"] == exercise_id)
    
    async def update_session_exercise(
        self, 
        session_id: UUID, 
        session_exercise_id: UUID, 
        user_id: UUID, 
        exercise_data: SessionExerciseEdit
    ) -> Dict[str, Any]:
        """
        Update the note of an exercise in a session, or replace it with another exercise.
        
        Only an exercise without sets can be replaced. Its note is removed.
        
        Args:
            session_id: UUID of the session
            session_exercise_id: UUID of the exercise in that session
            user_id: UUID of the user (for data isolation)
            exercise_data: Session exercise update data
            
        Returns:
            Dict containing the updated session exercise. A replaced one has the same 
            shape as in get_active_session.
            
        Raises:
            SessionNotFoundError: If the session is not found
            SessionExerciseNotFoundError: If the exercise is not in that session
            SessionNotActiveError: If replacing in a session that is not active
            ExerciseNotFoundError: If the new exercise is not the user's
            SessionExerciseConflictError: If the exercise has sets, or the new one is already in the session
        """
        if exercise_data.exercise_id:
            return await self._replace_session_exercise(
                session_id, session_exercise_id, user_id, exercise_data
            )
        
        if not self.session_repository.session_exists(session_id, user_id):
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        updated_exercise = self.session_repository.update_session_exercise(
            session_id, 
            session_exercise_id, 
            {"notes": exercise_data.notes.strip() or None}
        )
        
        if not updated_exercise:
            raise SessionExerciseNotFoundError(
                f"Session exercise with ID {session_exercise_id} not found"
            )
        
        return updated_exercise
    
    async def _replace_session_exercise(
        self, 
        session_id: UUID, 
        session_exercise_id: UUID, 
        user_id: UUID, 
        exercise_data: SessionExerciseEdit
    ) -> Dict[str, Any]:
        """Put another exercise in the place of one without sets. See update_session_exercise."""
        exercises = self._get_active_exercises(session_id, user_id)
        current = self._find_session_exercise(exercises, session_exercise_id)
        exercise_id = str(exercise_data.exercise_id)
        
        # Already replaced when the request is repeated after a lost connection
        if current["exercise_id"] != exercise_id:
            if current["exercise_sets"]:
                raise SessionExerciseConflictError(
                    "This exercise already has sets. Add a new one instead."
                )
            if any(e["exercise_id"] == exercise_id for e in exercises):
                raise SessionExerciseConflictError("This exercise is already in the workout.")
            self._check_exercise_owner(exercise_data.exercise_id, user_id)
            
            self.session_repository.update_session_exercise(
                session_id, 
                session_exercise_id, 
                {"exercise_id": exercise_id, "notes": (exercise_data.notes or "").strip() or None}
            )
        
        session = await self.get_active_session(user_id)
        return self._find_session_exercise(session["exercises"], session_exercise_id)
    
    def _get_active_exercises(self, session_id: UUID, user_id: UUID) -> List[Dict[str, Any]]:
        """Get the ordered exercises of a session, which must be the user's active one."""
        session = self.session_repository.get_active_session_with_exercises(user_id)
        
        if session and session["id"] == str(session_id):
            return session["exercises"]
        
        if not self.session_repository.session_exists(session_id, user_id):
            raise SessionNotFoundError(f"Session with ID {session_id} not found")
        
        raise SessionNotActiveError("This workout has ended, its exercises can't be changed.")
    
    def _find_session_exercise(
        self, 
        exercises: List[Dict[str, Any]], 
        session_exercise_id: UUID
    ) -> Dict[str, Any]:
        """Find an exercise of a session by its ID in that session."""
        for exercise in exercises:
            if exercise["id"] == str(session_exercise_id):
                return exercise
        
        raise SessionExerciseNotFoundError(
            f"Session exercise with ID {session_exercise_id} not found"
        )
    
    def _check_exercise_owner(self, exercise_id: UUID, user_id: UUID) -> None:
        """The database only checks who owns the session, not who owns the exercise."""
        if not self.exercise_repository.exercise_exists(exercise_id, user_id):
            raise ExerciseNotFoundError(f"Exercise with ID {exercise_id} not found")
    
    async def complete_session(
        self, 
        session_id: UUID, 
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Mark a session as completed.
        
        This method:
        1. Verifies the session exists and is active
        2. Sets status to "completed"
        3. Records the completion timestamp
        4. Calculates session duration
        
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
