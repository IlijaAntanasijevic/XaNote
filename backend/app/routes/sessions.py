"""
Session API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict, Optional, Tuple
from uuid import UUID
import logging

from app.models.schemas import WorkoutSessionCreate, WorkoutSessionUpdate, WorkoutSession
from app.services.session_service import (
    SessionService, 
    SessionNotFoundError, 
    ActiveSessionExistsError,
    SessionNotActiveError
)
from app.middleware.auth import get_current_user_id, get_user_context, get_user_context

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Dict)
async def create_session(
    session_data: WorkoutSessionCreate,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Create a new workout session from a template.
    
    This endpoint:
    - Checks for existing active sessions (enforces single active session constraint)
    - Creates the session with status "active"
    - Copies all exercises from the template to the session
    - Returns the session with exercises
    
    Args:
        session_data: Session creation data containing template_id
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the created session with exercises
        
    Raises:
        HTTPException 409: If user already has an active session
        HTTPException 400: If creation fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        result = await session_service.create_session_from_template(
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> List[Dict]:
    """
    Get all workout sessions for the current user.
    
    Args:
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        List of workout sessions
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        sessions = await session_service.get_all_sessions(UUID(user_id))
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sessions. Please try again."
        )


@router.get("/active", response_model=Optional[Dict])
async def get_active_session(
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Optional[Dict]:
    """
    Get the active workout session for the current user, if one exists.
    
    Args:
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the active session with exercises, or None if no active session
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        active_session = await session_service.get_active_session(UUID(user_id))
        return active_session
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve active session: {str(e)}"
        )


@router.get("/{session_id}", response_model=Dict)
async def get_session(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Get a specific workout session by ID with all exercises and sets.
    
    Args:
        session_id: UUID of the session
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the session with exercises
        
    Raises:
        HTTPException: If session not found or retrieval fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        session = await session_service.get_session(session_id, UUID(user_id))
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Update a workout session's status or completion time.
    
    Args:
        session_id: UUID of the session to update
        session_data: Session update data
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the updated session
        
    Raises:
        HTTPException: If session not found or update fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        updated_session = await session_service.update_session(
            session_id, 
            UUID(user_id), 
            session_data
        )
        return updated_session
    except SessionNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update session. Please try again."
        )


@router.post("/{session_id}/complete", response_model=Dict)
async def complete_session(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Mark a workout session as completed.
    
    This endpoint:
    - Verifies the session exists and is active
    - Sets status to "completed"
    - Records the completion timestamp
    - Calculates session duration
    
    Args:
        session_id: UUID of the session to complete
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the completed session with duration
        
    Raises:
        HTTPException 404: If session not found
        HTTPException 400: If session is not active or completion fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        completed_session = await session_service.complete_session(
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Mark a workout session as cancelled.
    
    This endpoint:
    - Verifies the session exists and is active
    - Sets status to "cancelled"
    - Records the cancellation timestamp
    - Preserves all saved set data
    
    Args:
        session_id: UUID of the session to cancel
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the cancelled session
        
    Raises:
        HTTPException 404: If session not found
        HTTPException 400: If session is not active or cancellation fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        cancelled_session = await session_service.cancel_session(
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> None:
    """
    Delete a workout session.
    
    Note: This will also delete all associated session_exercises and exercise_sets
    due to database CASCADE constraints.
    
    Args:
        session_id: UUID of the session to delete
        user_id: Current authenticated user ID (from dependency)
        
    Raises:
        HTTPException: If session not found or deletion fails
    """
    user_id, access_token = user_context
    session_service = SessionService(access_token=access_token)
    
    try:
        await session_service.delete_session(session_id, UUID(user_id))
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Create a new exercise set for a session exercise.
    
    If weight and reps are not provided in the request, they will be populated
    with values from the most recent set for this exercise.
    
    Args:
        session_id: UUID of the workout session
        set_data: Set creation data containing session_exercise_id, weight, and reps
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the created set
        
    Raises:
        HTTPException 404: If session exercise not found
        HTTPException 400: If creation fails
    """
    user_id, access_token = user_context
    set_service = SetService(access_token=access_token)
    
    try:
        # Create the set with data from request
        result = await set_service.create_set(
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Update an exercise set's weight and/or reps.
    
    Changes are persisted immediately.
    
    Args:
        session_id: UUID of the workout session
        set_id: UUID of the set to update
        set_data: Set update data containing optional weight and reps
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the updated set
        
    Raises:
        HTTPException 404: If set not found
        HTTPException 400: If update fails
    """
    user_id, access_token = user_context
    set_service = SetService(access_token=access_token)
    
    try:
        updated_set = await set_service.update_set(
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
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> None:
    """
    Delete an exercise set.
    
    The set is removed from the database.
    
    Args:
        session_id: UUID of the workout session
        set_id: UUID of the set to delete
        user_id: Current authenticated user ID (from dependency)
        
    Raises:
        HTTPException 404: If set not found
        HTTPException 400: If deletion fails
    """
    user_id, access_token = user_context
    set_service = SetService(access_token=access_token)
    
    try:
        await set_service.delete_set(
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
