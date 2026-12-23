"""
Session API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict, Optional, Tuple
from uuid import UUID
import logging

from app.models.schemas import SessionExerciseAdd, SessionExerciseEdit, WorkoutSessionCreate, WorkoutSessionUpdate, WorkoutSession
from app.services.session_service import (
    SessionService, 
    SessionNotFoundError, 
    ActiveSessionExistsError,
    SessionExerciseConflictError,
    SessionNotActiveError
)
from app.services.exercise_service import ExerciseNotFoundError
from app.services.template_service import TemplateNotFoundError
from app.middleware.auth import get_current_user_id, get_user_context, get_pooled_client
from app.database import get_supabase_client
from app.dependencies import get_session_service, get_set_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Dict)
async def create_session(
    session_data: WorkoutSessionCreate,
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> Dict:
    """
    Create a new workout session using pre-initialized service.
    
    This endpoint:
    - Checks for existing active sessions (enforces single active session constraint)
    - Creates the session with status "active"
    - Copies all exercises from the template to the session
    - Returns the session with exercises
    
    Args:
        session_data: Session creation data containing template_id
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        Dict containing the created session with exercises
        
    Raises:
        HTTPException 409: If user already has an active session
        HTTPException 400: If creation fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        result = await temp_service.create_session_from_template(
            UUID(user_id), 
            session_data
        )
        return result
    except ActiveSessionExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active workout session. Please complete or cancel it first."
        )
    except Exception as e:
        logger.error(f"Failed to create session for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create workout session. Please try again."
        )


@router.get("", response_model=List[WorkoutSession])
async def get_all_sessions(
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> List[Dict]:
    """
    Get all workout sessions using pre-initialized service.
    
    Args:
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        List of workout sessions
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        sessions = await temp_service.get_all_sessions(UUID(user_id))
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sessions. Please try again."
        )


@router.get("/active", response_model=Optional[Dict])
async def get_active_session(
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> Optional[Dict]:
    """
    Get the active workout session using pre-initialized service.
    
    Args:
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        Dict containing the active session with exercises, or None if no active session
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        active_session = await temp_service.get_active_session(UUID(user_id))
        return active_session
    except Exception as e:
        logger.error(f"Failed to retrieve active session for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve active session. Please try again."
        )


@router.get("/{session_id}", response_model=Dict)
async def get_session(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> Dict:
    """
    Get a specific workout session using pre-initialized service.
    
    Args:
        session_id: UUID of the session
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        Dict containing the session with exercises
        
    Raises:
        HTTPException: If session not found or retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        session = await temp_service.get_session(session_id, UUID(user_id))
        return session
    except SessionNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve session. Please try again."
        )


@router.put("/{session_id}", response_model=Dict)
async def update_session(
    session_id: UUID,
    session_data: WorkoutSessionUpdate,
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> Dict:
    """
    Update a workout session using pre-initialized service.
    
    Args:
        session_id: UUID of the session to update
        session_data: Session update data
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        Dict containing the updated session
        
    Raises:
        HTTPException: If session not found or update fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        updated_session = await temp_service.update_session(
            session_id, 
            UUID(user_id), 
            session_data
        )
        return updated_session
    except (SessionNotFoundError, TemplateNotFoundError) as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update session. Please try again."
        )


@router.post("/{session_id}/exercises", status_code=status.HTTP_201_CREATED, response_model=Dict)
async def add_session_exercise(
    session_id: UUID,
    exercise_data: SessionExerciseAdd,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Add an exercise to the active workout session.
    
    Args:
        session_id: UUID of the session
        exercise_data: Exercise to add and its place
        user_context: Tuple of (user_id, access_token) from dependency
        
    Returns:
        Dict containing the session exercise with its sets and last sets
        
    Raises:
        HTTPException 404: If the session, the exercise or the one it goes after is not found
        HTTPException 400: If the session is not active
        HTTPException 500: If adding fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        return await temp_service.add_session_exercise(session_id, UUID(user_id), exercise_data)
    except (SessionNotFoundError, SessionExerciseNotFoundError, ExerciseNotFoundError) as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except SessionNotActiveError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to add exercise to session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add exercise. Please try again."
        )


@router.put("/{session_id}/exercises/{session_exercise_id}", response_model=Dict)
async def update_session_exercise(
    session_id: UUID,
    session_exercise_id: UUID,
    exercise_data: SessionExerciseEdit,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Update the note of an exercise in a workout session, or replace the exercise.
    
    Args:
        session_id: UUID of the session
        session_exercise_id: UUID of the exercise in that session
        exercise_data: Session exercise update data
        user_context: Tuple of (user_id, access_token) from dependency
        
    Returns:
        Dict containing the updated session exercise
        
    Raises:
        HTTPException 404: If the session, the exercise in it or the new exercise is not found
        HTTPException 400: If replacing in a session that is not active
        HTTPException 409: If the exercise has sets, or the new one is already in the session
        HTTPException 500: If update fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        return await temp_service.update_session_exercise(
            session_id, 
            session_exercise_id, 
            UUID(user_id), 
            exercise_data
        )
    except (SessionNotFoundError, SessionExerciseNotFoundError, ExerciseNotFoundError) as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except SessionNotActiveError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except SessionExerciseConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to update session exercise {session_exercise_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update exercise. Please try again."
        )


@router.post("/{session_id}/complete", response_model=Dict)
async def complete_session(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> Dict:
    """
    Mark a workout session as completed using pre-initialized service.
    
    This endpoint:
    - Verifies the session exists and is active
    - Sets status to "completed"
    - Records the completion timestamp
    - Calculates session duration
    
    Args:
        session_id: UUID of the session to complete
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        Dict containing the completed session with duration
        
    Raises:
        HTTPException 404: If session not found
        HTTPException 400: If session is not active or completion fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        completed_session = await temp_service.complete_session(
            session_id, 
            UUID(user_id)
        )
        return completed_session
    except SessionNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except SessionNotActiveError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to complete session. Please try again."
        )


@router.post("/{session_id}/cancel", response_model=Dict)
async def cancel_session(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> Dict:
    """
    Mark a workout session as cancelled using pre-initialized service.
    
    This endpoint:
    - Verifies the session exists and is active
    - Sets status to "cancelled"
    - Records the cancellation timestamp
    - Preserves all saved set data
    
    Args:
        session_id: UUID of the session to cancel
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Returns:
        Dict containing the cancelled session
        
    Raises:
        HTTPException 404: If session not found
        HTTPException 400: If session is not active or cancellation fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        cancelled_session = await temp_service.cancel_session(
            session_id, 
            UUID(user_id)
        )
        return cancelled_session
    except SessionNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except SessionNotActiveError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to cancel session. Please try again."
        )


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    session_service: SessionService = Depends(get_session_service)
) -> None:
    """
    Delete a workout session using pre-initialized service.
    
    Note: This will also delete all associated session_exercises and exercise_sets
    due to database CASCADE constraints.
    
    Args:
        session_id: UUID of the session to delete
        user_context: Tuple of (user_id, access_token) from dependency
        session_service: Pre-initialized SessionService from container
        
    Raises:
        HTTPException: If session not found or deletion fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.session_service import SessionService
        temp_service = SessionService(client=authenticated_client)
        
        await temp_service.delete_session(session_id, UUID(user_id))
    except SessionNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete session. Please try again."
        )


# Set Management Routes

from app.services.set_service import SetService, SetNotFoundError, SessionExerciseNotFoundError
from app.models.schemas import ExerciseSetCreate, ExerciseSetUpdate
from decimal import Decimal


@router.post("/{session_id}/sets", status_code=status.HTTP_201_CREATED, response_model=Dict)
async def create_set(
    session_id: UUID,
    set_data: ExerciseSetCreate,
    user_context: Tuple[str, str] = Depends(get_user_context),
    set_service: SetService = Depends(get_set_service)
) -> Dict:
    """
    Create a new exercise set using pre-initialized service.
    
    If weight and reps are not provided in the request, they will be populated
    with values from the most recent set for this exercise.
    
    Args:
        session_id: UUID of the workout session
        set_data: Set creation data containing session_exercise_id, weight, and reps
        user_context: Tuple of (user_id, access_token) from dependency
        set_service: Pre-initialized SetService from container
        
    Returns:
        Dict containing the created set
        
    Raises:
        HTTPException 404: If session exercise not found
        HTTPException 400: If creation fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.set_service import SetService
        temp_service = SetService(client=authenticated_client)
        
        # Create the set with data from request
        result = await temp_service.create_set(
            session_exercise_id=set_data.session_exercise_id,
            weight=set_data.weight,
            reps=set_data.reps,
            user_id=UUID(user_id)
        )
        return result
    except SessionExerciseNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create set. Please try again."
        )


@router.put("/{session_id}/sets/{set_id}", response_model=Dict)
async def update_set(
    session_id: UUID,
    set_id: UUID,
    set_data: ExerciseSetUpdate,
    user_context: Tuple[str, str] = Depends(get_user_context),
    set_service: SetService = Depends(get_set_service)
) -> Dict:
    """
    Update an exercise set using pre-initialized service.
    
    Changes are persisted immediately.
    
    Args:
        session_id: UUID of the workout session
        set_id: UUID of the set to update
        set_data: Set update data containing optional weight and reps
        user_context: Tuple of (user_id, access_token) from dependency
        set_service: Pre-initialized SetService from container
        
    Returns:
        Dict containing the updated set
        
    Raises:
        HTTPException 404: If set not found
        HTTPException 400: If update fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.set_service import SetService
        temp_service = SetService(client=authenticated_client)
        
        updated_set = await temp_service.update_set(
            set_id=set_id,
            weight=set_data.weight,
            reps=set_data.reps,
            user_id=UUID(user_id)
        )
        return updated_set
    except SetNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update set. Please try again."
        )


@router.delete("/{session_id}/sets/{set_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_set(
    session_id: UUID,
    set_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    set_service: SetService = Depends(get_set_service)
) -> None:
    """
    Delete an exercise set using pre-initialized service.
    
    The set is removed from the database.
    
    Args:
        session_id: UUID of the workout session
        set_id: UUID of the set to delete
        user_context: Tuple of (user_id, access_token) from dependency
        set_service: Pre-initialized SetService from container
        
    Raises:
        HTTPException 404: If set not found
        HTTPException 400: If deletion fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.set_service import SetService
        temp_service = SetService(client=authenticated_client)
        
        await temp_service.delete_set(
            set_id=set_id,
            user_id=UUID(user_id)
        )
    except SetNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete set. Please try again."
        )