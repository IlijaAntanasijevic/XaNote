"""
Exercise API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Dict, Tuple
from uuid import UUID
import logging

from app.models.schemas import ExerciseCreate, ExerciseUpdate, Exercise
from app.services.exercise_service import ExerciseService, ExerciseNotFoundError
from app.middleware.auth import get_current_user_id, get_user_context, get_pooled_client
from app.database import get_supabase_client
from app.dependencies import get_exercise_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/exercises", tags=["exercises"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Exercise)
async def create_exercise(
    exercise_data: ExerciseCreate,
    user_context: Tuple[str, str] = Depends(get_user_context),
    exercise_service: ExerciseService = Depends(get_exercise_service)
) -> Dict:
    """
    Create a new exercise using pre-initialized service.
    
    Args:
        exercise_data: Exercise creation data (name)
        user_context: Tuple of (user_id, access_token) from dependency
        exercise_service: Pre-initialized ExerciseService from container
        
    Returns:
        Dict containing the created exercise
        
    Raises:
        HTTPException: If creation fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.exercise_service import ExerciseService
        temp_service = ExerciseService(client=authenticated_client)
        
        result = await temp_service.create_exercise(UUID(user_id), exercise_data)
        return result
    except Exception as e:
        logger.error(f"Failed to create exercise for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create exercise. Please try again."
        )


@router.get("", response_model=List[Exercise])
async def get_all_exercises(
    user_context: Tuple[str, str] = Depends(get_user_context),
    exercise_service: ExerciseService = Depends(get_exercise_service)
) -> List[Dict]:
    """
    Get all exercises for the current user using pre-initialized service.
    
    Args:
        user_context: Tuple of (user_id, access_token) from dependency
        exercise_service: Pre-initialized ExerciseService from container
        
    Returns:
        List of exercises sorted alphabetically by name
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.exercise_service import ExerciseService
        temp_service = ExerciseService(client=authenticated_client)
        
        exercises = await temp_service.get_all_exercises(UUID(user_id))
        return exercises
    except Exception as e:
        logger.error(f"Failed to retrieve exercises for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve exercises. Please try again."
        )


@router.get("/search", response_model=List[Exercise])
async def search_exercises(
    q: str = Query(..., description="Search query string"),
    user_context: Tuple[str, str] = Depends(get_user_context),
    exercise_service: ExerciseService = Depends(get_exercise_service)
) -> List[Dict]:
    """
    Search for exercises by name using pre-initialized service.
    
    Args:
        q: Search query string
        user_context: Tuple of (user_id, access_token) from dependency
        exercise_service: Pre-initialized ExerciseService from container
        
    Returns:
        List of matching exercises sorted alphabetically
        
    Raises:
        HTTPException: If search fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.exercise_service import ExerciseService
        temp_service = ExerciseService(client=authenticated_client)
        
        exercises = await temp_service.search_exercises(UUID(user_id), q)
        return exercises
    except Exception as e:
        logger.error(f"Failed to search exercises for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search exercises. Please try again."
        )


@router.get("/{exercise_id}", response_model=Exercise)
async def get_exercise(
    exercise_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    exercise_service: ExerciseService = Depends(get_exercise_service)
) -> Dict:
    """
    Get a specific exercise by ID using pre-initialized service.
    
    Args:
        exercise_id: UUID of the exercise
        user_context: Tuple of (user_id, access_token) from dependency
        exercise_service: Pre-initialized ExerciseService from container
        
    Returns:
        Dict containing the exercise
        
    Raises:
        HTTPException: If exercise not found or retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.exercise_service import ExerciseService
        temp_service = ExerciseService(client=authenticated_client)
        
        exercise = await temp_service.get_exercise(exercise_id, UUID(user_id))
        return exercise
    except ExerciseNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found."
        )
    except Exception as e:
        logger.error(f"Failed to retrieve exercise {exercise_id} for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve exercise. Please try again."
        )


@router.put("/{exercise_id}", response_model=Exercise)
async def update_exercise(
    exercise_id: UUID,
    exercise_data: ExerciseUpdate,
    user_context: Tuple[str, str] = Depends(get_user_context),
    exercise_service: ExerciseService = Depends(get_exercise_service)
) -> Dict:
    """
    Update an exercise's name using pre-initialized service.
    
    Args:
        exercise_id: UUID of the exercise to update
        exercise_data: Exercise update data (name)
        user_context: Tuple of (user_id, access_token) from dependency
        exercise_service: Pre-initialized ExerciseService from container
        
    Returns:
        Dict containing the updated exercise
        
    Raises:
        HTTPException: If exercise not found or update fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.exercise_service import ExerciseService
        temp_service = ExerciseService(client=authenticated_client)
        
        updated_exercise = await temp_service.update_exercise(
            exercise_id, 
            UUID(user_id), 
            exercise_data
        )
        return updated_exercise
    except ExerciseNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found."
        )
    except Exception as e:
        logger.error(f"Failed to update exercise {exercise_id} for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update exercise. Please try again."
        )


@router.delete("/{exercise_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_exercise(
    exercise_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    exercise_service: ExerciseService = Depends(get_exercise_service)
) -> None:
    """
    Delete an exercise from the library using pre-initialized service.
    
    Note: This removes the exercise from the library but preserves historical
    workout data that references it.
    
    Args:
        exercise_id: UUID of the exercise to delete
        user_context: Tuple of (user_id, access_token) from dependency
        exercise_service: Pre-initialized ExerciseService from container
        
    Raises:
        HTTPException: If exercise not found or deletion fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.exercise_service import ExerciseService
        temp_service = ExerciseService(client=authenticated_client)
        
        await temp_service.delete_exercise(exercise_id, UUID(user_id))
    except ExerciseNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found."
        )
    except Exception as e:
        logger.error(f"Failed to delete exercise {exercise_id} for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete exercise. Please try again."
        )
