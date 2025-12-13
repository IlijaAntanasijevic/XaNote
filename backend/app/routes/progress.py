"""
Progress tracking API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict, Optional, Tuple
from uuid import UUID

from app.services.progress_service import ProgressService
from app.middleware.auth import get_current_user_id, get_user_context
from app.database import get_supabase_client
from app.dependencies import get_progress_service
import logging


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/progress", tags=["progress"])


@router.get("/sessions", response_model=List[Dict])
async def get_session_history(
    limit: Optional[int] = None,
    user_context: Tuple[str, str] = Depends(get_user_context),
    progress_service: ProgressService = Depends(get_progress_service)
) -> List[Dict]:
    """
    Get workout session history using pre-initialized service.
    
    Returns all completed sessions ordered by most recent first.
    
    Args:
        limit: Optional limit on number of sessions to return
        user_context: Tuple of (user_id, access_token) from dependency
        progress_service: Pre-initialized ProgressService from container
        
    Returns:
        List of completed sessions with basic details
        
    Raises:
        HTTPException: If retrieval fails
        
    Validates: Requirements 6.1
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.progress_service import ProgressService
        temp_service = ProgressService(client=authenticated_client)
        
        sessions = await temp_service.get_session_history(
            UUID(user_id),
            limit=limit
        )
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve session history: {str(e)}"
        )


@router.get("/sessions/{session_id}", response_model=Dict)
async def get_session_detail(
    session_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    progress_service: ProgressService = Depends(get_progress_service)
) -> Dict:
    """
    Get detailed information for a specific workout session using pre-initialized service.
    
    Returns the session with all exercises, sets, weights, and reps.
    
    Args:
        session_id: UUID of the session
        user_context: Tuple of (user_id, access_token) from dependency
        progress_service: Pre-initialized ProgressService from container
        
    Returns:
        Dict containing complete session details
        
    Raises:
        HTTPException 404: If session not found
        HTTPException: If retrieval fails
        
    Validates: Requirements 6.2
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.progress_service import ProgressService
        temp_service = ProgressService(client=authenticated_client)
        
        session = await temp_service.get_session_detail(
            session_id,
            UUID(user_id)
        )
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session with ID {session_id} not found"
            )
        
        return session
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve session detail: {str(e)}"
        )


@router.get("/exercise/{exercise_id}", response_model=Dict)
async def get_exercise_progression(
    exercise_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    progress_service: ProgressService = Depends(get_progress_service)
) -> Dict:
    """
    Get progression data for a specific exercise using pre-initialized service.
    
    Returns all sessions containing the exercise with weight and rep data,
    ordered chronologically to show progression over time.
    
    Args:
        exercise_id: UUID of the exercise
        user_context: Tuple of (user_id, access_token) from dependency
        progress_service: Pre-initialized ProgressService from container
        
    Returns:
        Dict containing exercise info and progression data
        
    Raises:
        HTTPException 404: If exercise not found
        HTTPException: If retrieval fails
        
    Validates: Requirements 6.3, 6.4
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.progress_service import ProgressService
        temp_service = ProgressService(client=authenticated_client)
        
        progression_data = await temp_service.get_exercise_progression_data(
            UUID(user_id),
            exercise_id
        )
        
        if not progression_data.get("exercise"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Exercise with ID {exercise_id} not found"
            )
        
        return progression_data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve exercise progression: {str(e)}"
        )


@router.get("/exercise/{exercise_id}/sessions", response_model=List[Dict])
async def get_sessions_by_exercise(
    exercise_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    progress_service: ProgressService = Depends(get_progress_service)
) -> List[Dict]:
    """
    Get all completed sessions containing a specific exercise using pre-initialized service.
    
    Filters workout history to show only sessions that include the specified exercise.
    
    Args:
        exercise_id: UUID of the exercise
        user_context: Tuple of (user_id, access_token) from dependency
        progress_service: Pre-initialized ProgressService from container
        
    Returns:
        List of sessions containing the exercise
        
    Raises:
        HTTPException: If retrieval fails
        
    Validates: Requirements 6.3
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.progress_service import ProgressService
        temp_service = ProgressService(client=authenticated_client)
        
        sessions = await temp_service.get_sessions_by_exercise(
            UUID(user_id),
            exercise_id
        )
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve sessions by exercise: {str(e)}"
        )


@router.get("/summary", response_model=Dict)
async def get_progress_summary(
    user_context: Tuple[str, str] = Depends(get_user_context),
    progress_service: ProgressService = Depends(get_progress_service)
) -> Dict:
    """
    Get an overall progress summary using pre-initialized service.
    
    Provides high-level statistics about workout history including:
    - Total completed sessions
    - Total exercises in library
    - Recent sessions
    - Most frequently used exercises
    
    Args:
        user_context: Tuple of (user_id, access_token) from dependency
        progress_service: Pre-initialized ProgressService from container
        
    Returns:
        Dict containing summary statistics
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.progress_service import ProgressService
        temp_service = ProgressService(client=authenticated_client)
        
        summary = await temp_service.get_progress_summary(UUID(user_id))
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve progress summary: {str(e)}"
        )


@router.get("/template/{template_id}/last-workout", response_model=Optional[Dict])
async def get_last_template_workout(
    template_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    progress_service: ProgressService = Depends(get_progress_service)
) -> Optional[Dict]:
    """
    Get the last completed workout data for a specific template using pre-initialized service.
    
    Returns exercise data with sets from the most recent completed session
    using this template. Useful for auto-populating weights/reps when
    starting a new workout.
    
    Args:
        template_id: UUID of the template
        user_context: Tuple of (user_id, access_token) from dependency
        progress_service: Pre-initialized ProgressService from container
        
    Returns:
        Dict mapping exercise_id to sets data, or None if no previous workout
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.progress_service import ProgressService
        temp_service = ProgressService(client=authenticated_client)
        
        last_workout = await temp_service.get_last_template_workout(
            UUID(user_id),
            template_id
        )
        return last_workout
    except Exception as e:
        logger.error(f"Failed to get last template workout: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve last template workout: {str(e)}"
        )
