"""
Tests for the service dependency injection container.
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock

from app.services.container import (
    ServiceContainer, 
    ServiceContainerError,
    get_service_container,
    initialize_service_container,
    shutdown_service_container
)


class TestServiceContainer:
    """Test cases for ServiceContainer class."""
    
    def test_container_initialization(self):
        """Test that container can be created."""
        container = ServiceContainer()
        assert not container.is_initialized()
        assert container.get_service_stats()['initialized'] is False
        assert container.get_service_stats()['service_count'] == 0
    
    def test_get_service_before_initialization_fails(self):
        """Test that getting service before initialization raises error."""
        container = ServiceContainer()
        
        with pytest.raises(ServiceContainerError) as exc_info:
            container.get_service('exercise')
        
        assert "not initialized" in str(exc_info.value)
    
    def test_get_nonexistent_service_fails(self):
        """Test that getting non-existent service raises error."""
        container = ServiceContainer()
        container._initialized = True  # Mock initialization
        container._services = {'exercise': Mock()}
        
        with pytest.raises(ServiceContainerError) as exc_info:
            container.get_service('nonexistent')
        
        assert "not found" in str(exc_info.value)
        assert "Available services" in str(exc_info.value)
    
    def test_get_available_services(self):
        """Test getting list of available services."""
        container = ServiceContainer()
        container._services = {'exercise': Mock(), 'template': Mock()}
        
        services = container.get_available_services()
        assert 'exercise' in services
        assert 'template' in services
        assert len(services) == 2
    
    def test_get_service_stats(self):
        """Test getting container statistics."""
        container = ServiceContainer()
        container._initialized = True
        container._services = {'exercise': Mock(), 'template': Mock()}
        container._clients = {'exercise': Mock(), 'template': Mock()}
        
        stats = container.get_service_stats()
        assert stats['initialized'] is True
        assert stats['service_count'] == 2
        assert stats['clients_allocated'] == 2
        assert 'exercise' in stats['services']
        assert 'template' in stats['services']
    
    @pytest.mark.asyncio
    async def test_initialize_creates_services(self):
        """Test that initialization creates all expected services."""
        container = ServiceContainer()
        
        # Mock the connection pool
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            await container.initialize()
        
        assert container.is_initialized()
        
        # Check that all expected services are created
        expected_services = [
            'auth', 'exercise', 'template', 'session', 
            'set', 'progression', 'progress', 'email'
        ]
        
        for service_name in expected_services:
            assert service_name in container.get_available_services()
            service = container.get_service(service_name)
            assert service is not None
    
    @pytest.mark.asyncio
    async def test_initialize_only_once(self):
        """Test that initialization only happens once."""
        container = ServiceContainer()
        
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            await container.initialize()
            initial_services = container.get_available_services()
            
            # Initialize again
            await container.initialize()
            second_services = container.get_available_services()
        
        # Should be the same
        assert initial_services == second_services
        assert container.is_initialized()
    
    @pytest.mark.asyncio
    async def test_shutdown_cleans_up(self):
        """Test that shutdown cleans up resources."""
        container = ServiceContainer()
        
        # Mock initialization
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        mock_pool.return_client = AsyncMock()
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            await container.initialize()
            assert container.is_initialized()
            
            await container.shutdown()
        
        assert not container.is_initialized()
        assert len(container.get_available_services()) == 0
        
        # Verify clients were returned to pool
        assert mock_pool.return_client.call_count > 0
    
    @pytest.mark.asyncio
    async def test_initialization_failure_cleanup(self):
        """Test that initialization failure cleans up allocated resources."""
        container = ServiceContainer()
        
        # Mock pool that fails during service creation
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        mock_pool.return_client = AsyncMock()
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            # Mock service creation to fail
            with patch('app.services.container.ExerciseService', side_effect=Exception("Service creation failed")):
                with pytest.raises(ServiceContainerError):
                    await container.initialize()
        
        # Should not be initialized and should have cleaned up
        assert not container.is_initialized()
        assert mock_pool.return_client.call_count > 0


class TestGlobalFunctions:
    """Test cases for global container functions."""
    
    def test_get_service_container_singleton(self):
        """Test that get_service_container returns same instance."""
        container1 = get_service_container()
        container2 = get_service_container()
        
        assert container1 is container2
    
    @pytest.mark.asyncio
    async def test_initialize_service_container(self):
        """Test global container initialization."""
        # Mock the connection pool
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            container = await initialize_service_container()
        
        assert container.is_initialized()
        assert len(container.get_available_services()) > 0
        
        # Clean up
        await container.shutdown()
    
    @pytest.mark.asyncio
    async def test_shutdown_service_container(self):
        """Test global container shutdown."""
        # Initialize first
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        mock_pool.return_client = AsyncMock()
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            await initialize_service_container()
            
            # Now shutdown
            await shutdown_service_container()
        
        # Should create a new container instance after shutdown
        new_container = get_service_container()
        assert not new_container.is_initialized()


class TestServiceReuse:
    """Test cases for service reuse functionality."""
    
    @pytest.mark.asyncio
    async def test_same_service_instance_returned(self):
        """Test that the same service instance is returned on multiple calls."""
        container = ServiceContainer()
        
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            await container.initialize()
        
        # Get the same service multiple times
        service1 = container.get_service('exercise')
        service2 = container.get_service('exercise')
        service3 = container.get_service('exercise')
        
        # Should be the exact same instance (singleton behavior)
        assert service1 is service2
        assert service2 is service3
        
        await container.shutdown()
    
    @pytest.mark.asyncio
    async def test_different_services_are_different_instances(self):
        """Test that different services return different instances."""
        container = ServiceContainer()
        
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            await container.initialize()
        
        exercise_service = container.get_service('exercise')
        template_service = container.get_service('template')
        session_service = container.get_service('session')
        
        # Should be different instances
        assert exercise_service is not template_service
        assert template_service is not session_service
        assert exercise_service is not session_service
        
        await container.shutdown()