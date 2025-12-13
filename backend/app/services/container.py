"""
Service dependency injection container for managing service singletons.

This module implements a dependency injection container that pre-initializes
all services with pooled Supabase clients during application startup. This
eliminates the overhead of creating new service instances and clients for
each request, significantly improving performance.

The container ensures that:
1. Services are created once during startup with pooled clients
2. The same service instances are reused across all requests
3. No synchronous client creation occurs during request processing
4. Services have access to pre-warmed database connections
"""
import asyncio
import logging
from typing import Dict, Optional, Any
from supabase import Client

from app.database.connection_pool import get_connection_pool
from app.services.auth_service import AuthService
from app.services.exercise_service import ExerciseService
from app.services.template_service import TemplateService
from app.services.session_service import SessionService
from app.services.set_service import SetService
from app.services.progression_service import ProgressionService
from app.services.progress_service import ProgressService
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


class ServiceContainerError(Exception):
    """Exception raised when service container operations fail."""
    pass


class ServiceContainer:
    """
    Dependency injection container for managing service singletons.
    
    Pre-initializes all services with pooled clients during startup to eliminate
    per-request initialization overhead. Services are created once and reused
    across all requests.
    
    Requirements: 13.1, 13.3, 13.4
    """
    
    def __init__(self):
        """Initialize the service container."""
        self._services: Dict[str, Any] = {}
        self._clients: Dict[str, Client] = {}
        self._initialized = False
        self._lock = asyncio.Lock()
    
    async def initialize(self) -> None:
        """
        Initialize all services with pooled clients during startup.
        
        Pre-creates service instances with pooled Supabase clients to eliminate
        initialization overhead during request processing. This method should
        be called during FastAPI startup.
        
        Raises:
            ServiceContainerError: If initialization fails
        """
        if self._initialized:
            logger.warning("Service container already initialized")
            return
        
        async with self._lock:
            if self._initialized:  # Double-check after acquiring lock
                return
            
            try:
                logger.info("Initializing service container with pooled clients")
                
                # Get the connection pool (should be pre-warmed by this point)
                pool = get_connection_pool()
                
                # Pre-allocate clients for services that need them
                # We'll get multiple clients from the pool for different services
                logger.debug("Acquiring pooled clients for services")
                
                # Get clients for services that need database access
                auth_client = await pool.get_client()
                exercise_client = await pool.get_client()
                template_client = await pool.get_client()
                session_client = await pool.get_client()
                set_client = await pool.get_client()
                progression_client = await pool.get_client()
                progress_client = await pool.get_client()
                
                # Store clients for cleanup later
                self._clients = {
                    'auth': auth_client,
                    'exercise': exercise_client,
                    'template': template_client,
                    'session': session_client,
                    'set': set_client,
                    'progression': progression_client,
                    'progress': progress_client
                }
                
                # Pre-initialize all services with pooled clients
                logger.debug("Pre-initializing services")
                
                # AuthService - uses its own client management
                self._services['auth'] = AuthService(client=auth_client)
                
                # ExerciseService - pre-initialized with pooled client
                self._services['exercise'] = ExerciseService(client=exercise_client)
                
                # TemplateService - pre-initialized with pooled client
                self._services['template'] = TemplateService(client=template_client)
                
                # SessionService - pre-initialized with pooled client
                self._services['session'] = SessionService(client=session_client)
                
                # SetService - pre-initialized with pooled client
                self._services['set'] = SetService(client=set_client)
                
                # ProgressionService - pre-initialized with pooled client
                self._services['progression'] = ProgressionService(client=progression_client)
                
                # ProgressService - pre-initialized with pooled client
                self._services['progress'] = ProgressService(client=progress_client)
                
                # EmailService - doesn't need database client
                self._services['email'] = EmailService()
                
                self._initialized = True
                
                logger.info(f"Service container initialized with {len(self._services)} services")
                logger.debug(f"Available services: {list(self._services.keys())}")
                
            except Exception as e:
                logger.error(f"Failed to initialize service container: {e}")
                # Clean up any allocated clients on failure
                await self._cleanup_clients()
                raise ServiceContainerError(f"Service container initialization failed: {e}")
    
    def get_service(self, service_name: str) -> Any:
        """
        Get a pre-initialized service instance.
        
        Returns the singleton service instance that was created during startup.
        This eliminates the need to create new service instances for each request.
        
        Args:
            service_name: Name of the service to retrieve
                         Valid names: 'auth', 'exercise', 'template', 'session', 
                                    'set', 'progression', 'progress', 'email'
        
        Returns:
            The pre-initialized service instance
            
        Raises:
            ServiceContainerError: If container not initialized or service not found
        """
        if not self._initialized:
            raise ServiceContainerError(
                "Service container not initialized. Call initialize() during startup."
            )
        
        if service_name not in self._services:
            available_services = list(self._services.keys())
            raise ServiceContainerError(
                f"Service '{service_name}' not found. "
                f"Available services: {available_services}"
            )
        
        return self._services[service_name]
    
    def is_initialized(self) -> bool:
        """
        Check if the service container has been initialized.
        
        Returns:
            True if container is initialized, False otherwise
        """
        return self._initialized
    
    def get_available_services(self) -> list[str]:
        """
        Get list of available service names.
        
        Returns:
            List of service names that can be retrieved with get_service()
        """
        return list(self._services.keys())
    
    async def shutdown(self) -> None:
        """
        Shutdown the service container and clean up resources.
        
        Returns all pooled clients back to the connection pool and clears
        service instances. This should be called during application shutdown.
        """
        if not self._initialized:
            return
        
        async with self._lock:
            logger.info("Shutting down service container")
            
            # Clean up clients
            await self._cleanup_clients()
            
            # Clear services
            self._services.clear()
            self._initialized = False
            
            logger.info("Service container shutdown complete")
    
    async def _cleanup_clients(self) -> None:
        """
        Return all allocated clients back to the connection pool.
        
        Internal method to clean up pooled clients during shutdown or
        initialization failure.
        """
        if not self._clients:
            return
        
        pool = get_connection_pool()
        
        for service_name, client in self._clients.items():
            try:
                await pool.return_client(client)
                logger.debug(f"Returned {service_name} client to pool")
            except Exception as e:
                logger.warning(f"Failed to return {service_name} client to pool: {e}")
        
        self._clients.clear()
    
    def get_service_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the service container.
        
        Returns:
            Dict containing container statistics:
                - initialized: Whether container is initialized
                - service_count: Number of services in container
                - services: List of available service names
                - clients_allocated: Number of pooled clients allocated
        """
        return {
            'initialized': self._initialized,
            'service_count': len(self._services),
            'services': list(self._services.keys()),
            'clients_allocated': len(self._clients)
        }


# Global service container instance
_service_container: Optional[ServiceContainer] = None


def get_service_container() -> ServiceContainer:
    """
    Get the global service container instance.
    
    Creates the container on first access (lazy initialization).
    Note: Call initialize() on the container during application startup.
    
    Returns:
        ServiceContainer: Global service container instance
    """
    global _service_container
    if _service_container is None:
        _service_container = ServiceContainer()
    return _service_container


async def initialize_service_container() -> ServiceContainer:
    """
    Initialize and return the global service container.
    
    This should be called during application startup after the connection
    pool has been pre-warmed. It pre-initializes all services with pooled
    clients to eliminate per-request initialization overhead.
    
    Returns:
        ServiceContainer: The initialized service container instance
        
    Raises:
        ServiceContainerError: If initialization fails
    """
    container = get_service_container()
    await container.initialize()
    return container


async def shutdown_service_container() -> None:
    """
    Shutdown the global service container.
    
    This should be called during application shutdown to clean up resources
    and return pooled clients back to the connection pool.
    """
    global _service_container
    if _service_container is not None:
        await _service_container.shutdown()
        _service_container = None