"""
Template API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Body
from typing import List, Dict, Optional, Tuple
from uuid import UUID

from app.models.schemas import WorkoutTemplateCreate, WorkoutTemplateUpdate, WorkoutTemplate
from app.services.template_service import TemplateService, TemplateNotFoundError
from app.middleware.auth import get_current_user_id, get_user_context
import logging


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Dict)
async def create_template(
    template_data: WorkoutTemplateCreate,
    exercise_ids: Optional[List[UUID]] = Body(None, description="Optional list of exercise IDs to add to template"),
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Create a new workout template.
    
    Args:
        template_data: Template creation data (name)
        exercise_ids: Optional list of exercise UUIDs to add to template in order
        user_context: Tuple of (user_id, access_token) from dependency
        
    Returns:
        Dict containing the created template with exercises
        
    Raises:
        HTTPException: If creation fails
    """
    user_id, access_token = user_context
    template_service = TemplateService(access_token=access_token)
    
    try:
        result = await template_service.create_template(
            UUID(user_id), 
            template_data,
            exercise_ids
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create template. Please try again."
        )


@router.get("", response_model=List[WorkoutTemplate])
async def get_all_templates(
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> List[Dict]:
    """
    Get all workout templates for the current user.
    
    Args:
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        List of workout templates
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    template_service = TemplateService(access_token=access_token)
    
    try:
        templates = await template_service.get_all_templates(UUID(user_id))
        return templates
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve templates. Please try again."
        )


@router.get("/{template_id}", response_model=Dict)
async def get_template(
    template_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Get a specific workout template by ID with all associated exercises.
    
    Args:
        template_id: UUID of the template
        user_id: Current authenticated user ID (from dependency)
        
    Returns:
        Dict containing the template with exercises
        
    Raises:
        HTTPException: If template not found or retrieval fails
    """
    user_id, access_token = user_context
    template_service = TemplateService(access_token=access_token)
    
    try:
        template = await template_service.get_template(template_id, UUID(user_id))
        return template
    except TemplateNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve template. Please try again."
        )


@router.put("/{template_id}", response_model=Dict)
async def update_template(
    template_id: UUID,
    template_data: WorkoutTemplateUpdate,
    exercise_ids: Optional[List[UUID]] = Body(None, description="Optional list of exercise IDs to replace current exercises"),
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> Dict:
    """
    Update a workout template's name and/or exercises.
    
    Note: This updates the template but preserves historical workout sessions
    created from it, as per requirements 3.4 and 3.5.
    
    Args:
        template_id: UUID of the template to update
        template_data: Template update data (name)
        exercise_ids: Optional list of exercise UUIDs to replace current exercises
        user_context: Tuple of (user_id, access_token) from dependency
        
    Returns:
        Dict containing the updated template with exercises
        
    Raises:
        HTTPException: If template not found or update fails
    """
    user_id, access_token = user_context
    template_service = TemplateService(access_token=access_token)
    
    try:
        updated_template = await template_service.update_template(
            template_id, 
            UUID(user_id), 
            template_data,
            exercise_ids
        )
        return updated_template
    except TemplateNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update template. Please try again."
        )


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(
    template_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context)
) -> None:
    """
    Delete a workout template.
    
    Note: This removes the template but preserves historical workout sessions
    created from it, as per requirements 3.4 and 3.5.
    
    Args:
        template_id: UUID of the template to delete
        user_id: Current authenticated user ID (from dependency)
        
    Raises:
        HTTPException: If template not found or deletion fails
    """
    user_id, access_token = user_context
    template_service = TemplateService(access_token=access_token)
    
    try:
        await template_service.delete_template(template_id, UUID(user_id))
    except TemplateNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete template. Please try again."
        )
