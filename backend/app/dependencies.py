"""
FastAPI dependencies for accessing pre-initialized services.

This module provides dependency functions that retrieve services from the
pre-initialized service container instead of creating new instances for
each request. This eliminates service initialization overhead and improves
performance.
"""
from typing import Any
from fastapi import HTTPException, status

from app.services.container import get_service_container, ServiceContainerError


def get_exercise_service() -> Any:
    """
    Dependency to get the pre-initialized ExerciseService.
    
    Returns:
        ExerciseService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('exercise')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_template_service() -> Any:
    """
    Dependency to get the pre-initialized TemplateService.
    
    Returns:
        TemplateService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('template')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_session_service() -> Any:
    """
    Dependency to get the pre-initialized SessionService.
    
    Returns:
        SessionService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('session')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_set_service() -> Any:
    """
    Dependency to get the pre-initialized SetService.
    
    Returns:
        SetService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('set')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_progress_service() -> Any:
    """
    Dependency to get the pre-initialized ProgressService.
    
    Returns:
        ProgressService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('progress')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_progression_service() -> Any:
    """
    Dependency to get the pre-initialized ProgressionService.
    
    Returns:
        ProgressionService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('progression')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_auth_service() -> Any:
    """
    Dependency to get the pre-initialized AuthService.
    
    Returns:
        AuthService: Pre-initialized service instance with pooled client
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('auth')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )


def get_email_service() -> Any:
    """
    Dependency to get the pre-initialized EmailService.
    
    Returns:
        EmailService: Pre-initialized service instance
        
    Raises:
        HTTPException: If service container is not initialized
    """
    try:
        container = get_service_container()
        return container.get_service('email')
    except ServiceContainerError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Service unavailable: {str(e)}"
        )