"""
Template API routes.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Body
from typing import List, Dict, Optional, Tuple
from uuid import UUID

from app.models.schemas import WorkoutTemplateCreate, WorkoutTemplateUpdate, WorkoutTemplate
from app.services.template_service import TemplateService, TemplateNotFoundError
from app.middleware.auth import get_current_user_id, get_user_context, get_pooled_client
from app.database import get_supabase_client
from app.dependencies import get_template_service
import logging


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Dict)
async def create_template(
    template_data: WorkoutTemplateCreate,
    exercise_ids: Optional[List[UUID]] = Body(None, description="Optional list of exercise IDs to add to template"),
    user_context: Tuple[str, str] = Depends(get_user_context),
    template_service: TemplateService = Depends(get_template_service)
) -> Dict:
    """
    Create a new workout template using pre-initialized service.
    
    Args:
        template_data: Template creation data (name)
        exercise_ids: Optional list of exercise UUIDs to add to template in order
        user_context: Tuple of (user_id, access_token) from dependency
        template_service: Pre-initialized TemplateService from container
        
    Returns:
        Dict containing the created template with exercises
        
    Raises:
        HTTPException: If creation fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.template_service import TemplateService
        temp_service = TemplateService(client=authenticated_client)
        
        result = await temp_service.create_template(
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
    user_context: Tuple[str, str] = Depends(get_user_context),
    template_service: TemplateService = Depends(get_template_service)
) -> List[Dict]:
    """
    Get all workout templates using pre-initialized service.
    
    Args:
        user_context: Tuple of (user_id, access_token) from dependency
        template_service: Pre-initialized TemplateService from container
        
    Returns:
        List of workout templates
        
    Raises:
        HTTPException: If retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.template_service import TemplateService
        temp_service = TemplateService(client=authenticated_client)
        
        templates = await temp_service.get_all_templates(UUID(user_id))
        return templates
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve templates. Please try again."
        )


@router.get("/{template_id}", response_model=Dict)
async def get_template(
    template_id: UUID,
    user_context: Tuple[str, str] = Depends(get_user_context),
    template_service: TemplateService = Depends(get_template_service)
) -> Dict:
    """
    Get a specific workout template using pre-initialized service.
    
    Args:
        template_id: UUID of the template
        user_context: Tuple of (user_id, access_token) from dependency
        template_service: Pre-initialized TemplateService from container
        
    Returns:
        Dict containing the template with exercises
        
    Raises:
        HTTPException: If template not found or retrieval fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.template_service import TemplateService
        temp_service = TemplateService(client=authenticated_client)
        
        template = await temp_service.get_template(template_id, UUID(user_id))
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
    user_context: Tuple[str, str] = Depends(get_user_context),
    template_service: TemplateService = Depends(get_template_service)
) -> Dict:
    """
    Update a workout template using pre-initialized service.
    
    Note: This updates the template but preserves historical workout sessions
    created from it, as per requirements 3.4 and 3.5.
    
    Args:
        template_id: UUID of the template to update
        template_data: Template update data (name)
        exercise_ids: Optional list of exercise UUIDs to replace current exercises
        user_context: Tuple of (user_id, access_token) from dependency
        template_service: Pre-initialized TemplateService from container
        
    Returns:
        Dict containing the updated template with exercises
        
    Raises:
        HTTPException: If template not found or update fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.template_service import TemplateService
        temp_service = TemplateService(client=authenticated_client)
        
        updated_template = await temp_service.update_template(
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
    user_context: Tuple[str, str] = Depends(get_user_context),
    template_service: TemplateService = Depends(get_template_service)
) -> None:
    """
    Delete a workout template using pre-initialized service.
    
    Note: This removes the template but preserves historical workout sessions
    created from it, as per requirements 3.4 and 3.5.
    
    Args:
        template_id: UUID of the template to delete
        user_context: Tuple of (user_id, access_token) from dependency
        template_service: Pre-initialized TemplateService from container
        
    Raises:
        HTTPException: If template not found or deletion fails
    """
    user_id, access_token = user_context
    
    try:
        # Create authenticated client for this request
        authenticated_client = get_supabase_client(access_token)
        
        # Create a temporary service instance with the authenticated client
        from app.services.template_service import TemplateService
        temp_service = TemplateService(client=authenticated_client)
        
        await temp_service.delete_template(template_id, UUID(user_id))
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
