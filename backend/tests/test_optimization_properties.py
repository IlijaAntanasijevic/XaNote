"""
Property-based tests for API performance optimizations.

This module contains property-based tests that validate the correctness
properties defined in the design document for the API performance optimization
feature. These tests use Hypothesis to generate random test cases and verify
that the optimizations work correctly across a wide range of inputs.

**Feature: api-performance-optimization, Property 8: Pre-warmed pool availability**
**Feature: api-performance-optimization, Property 9: Service reuse across requests**
**Feature: api-performance-optimization, Property 10: No synchronous client creation in handlers**
**Validates: Requirements 11.1, 13.2, 12.4**
"""
import pytest
import asyncio
import time
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from hypothesis import given, strategies as st, settings, assume
from typing import List, Dict, Any

from app.database.connection_pool import ConnectionPool, get_connection_pool, initialize_connection_pool
from app.services.container import ServiceContainer, get_service_container, initialize_service_container
from app.dependencies import (
    get_exercise_service, get_template_service, get_session_service,
    get_set_service, get_progress_service, get_auth_service
)


class TestPreWarmedPoolAvailability:
    """
    Property tests for pre-warmed connection pool availability.
    
    **Feature: api-performance-optimization, Property 8: Pre-warmed pool availability**
    **Validates: Requirements 11.1**
    
    Tests that the connection pool has pre-warmed clients available on startup,
    eliminating first-request latency.
    """
    
    @given(min_connections=st.integers(min_value=1, max_value=10))
    @settings(max_examples=20, deadline=5000)
    @pytest.mark.asyncio
    async def test_pool_has_prewarmed_clients_on_startup(self, min_connections: int):
        """
        Property: For any minimum connection count, after initialization,
        the pool should have at least that many connections available immediately.
        
        **Feature: api-performance-optimization, Property 8: Pre-warmed pool availability**
        **Validates: Requirements 11.1**
        """
        # Mock settings and client creation
        mock_settings = Mock()
        mock_settings.supabase_url = "https://test.supabase.co"
        mock_settings.supabase_key = "test_key"
        
        # Create mock clients for pre-warming
        mock_clients = [Mock() for _ in range(min_connections)]
        
        with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
            with patch('app.database.connection_pool.create_client', side_effect=mock_clients):
                # Create a fresh pool for this test
                pool = ConnectionPool(max_connections=max(min_connections + 5, 10))
                
                # Initialize with the specified minimum connections
                await pool.initialize(min_connections=min_connections)
                
                try:
                    # Property: Pool should have at least min_connections available immediately
                    stats = await pool.get_pool_stats()
                    
                    # The pool should have exactly min_connections available (none active yet)
                    assert stats['available'] >= min_connections, (
                        f"Pool should have at least {min_connections} pre-warmed connections, "
                        f"but only has {stats['available']}"
                    )
                    
                    # No connections should be active yet
                    assert stats['active'] == 0, (
                        f"No connections should be active on startup, but {stats['active']} are active"
                    )
                    
                    # Pool should be initialized
                    assert pool._initialized is True, "Pool should be marked as initialized"
                    
                    # Maintenance task should be running
                    assert pool._maintenance_task is not None, "Maintenance task should be created"
                    assert not pool._maintenance_task.done(), "Maintenance task should be running"
                    
                finally:
                    # Clean up
                    await pool.close_all()
    
    @given(
        min_connections=st.integers(min_value=2, max_value=8),
        requests_count=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=15, deadline=5000)
    @pytest.mark.asyncio
    async def test_prewarmed_clients_available_immediately(self, min_connections: int, requests_count: int):
        """
        Property: For any number of concurrent requests up to the pre-warmed count,
        all requests should get clients immediately without waiting.
        
        **Feature: api-performance-optimization, Property 8: Pre-warmed pool availability**
        **Validates: Requirements 11.1**
        """
        # Ensure we don't request more clients than we pre-warm
        assume(requests_count <= min_connections)
        
        mock_settings = Mock()
        mock_settings.supabase_url = "https://test.supabase.co"
        mock_settings.supabase_key = "test_key"
        
        mock_clients = [Mock() for _ in range(min_connections)]
        
        with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
            with patch('app.database.connection_pool.create_client', side_effect=mock_clients):
                pool = ConnectionPool(max_connections=min_connections + 5)
                
                # Pre-warm the pool
                await pool.initialize(min_connections=min_connections)
                
                try:
                    # Property: Getting pre-warmed clients should be immediate (< 50ms each)
                    start_time = time.time()
                    
                    clients = []
                    for i in range(requests_count):
                        request_start = time.time()
                        client = await pool.get_client()
                        request_time = (time.time() - request_start) * 1000  # Convert to ms
                        
                        # Each request should be very fast (< 50ms) since clients are pre-warmed
                        assert request_time < 50, (
                            f"Request {i+1} took {request_time:.2f}ms, should be < 50ms with pre-warming"
                        )
                        
                        clients.append(client)
                    
                    total_time = (time.time() - start_time) * 1000
                    
                    # Total time for all requests should be reasonable
                    assert total_time < (requests_count * 50), (
                        f"Total time {total_time:.2f}ms too high for {requests_count} pre-warmed requests"
                    )
                    
                    # Verify we got the expected number of clients
                    assert len(clients) == requests_count
                    
                    # All clients should be from the pre-warmed pool (mock clients)
                    for client in clients:
                        assert client in mock_clients, "Client should be from pre-warmed pool"
                    
                    # Return clients to pool
                    for client in clients:
                        await pool.return_client(client)
                    
                finally:
                    await pool.close_all()


class TestServiceReuseAcrossRequests:
    """
    Property tests for service reuse across requests.
    
    **Feature: api-performance-optimization, Property 9: Service reuse across requests**
    **Validates: Requirements 13.2**
    
    Tests that the same service instances are reused across multiple requests,
    eliminating service initialization overhead.
    """
    
    @given(
        service_names=st.lists(
            st.sampled_from(['exercise', 'template', 'session', 'set', 'progress', 'auth']),
            min_size=1,
            max_size=6,
            unique=True
        ),
        request_count=st.integers(min_value=2, max_value=10)
    )
    @settings(max_examples=20, deadline=5000)
    @pytest.mark.asyncio
    async def test_same_service_instances_reused_across_requests(
        self, 
        service_names: List[str], 
        request_count: int
    ):
        """
        Property: For any set of services and any number of requests,
        the same service instance should be returned for each service across all requests.
        
        **Feature: api-performance-optimization, Property 9: Service reuse across requests**
        **Validates: Requirements 13.2**
        """
        # Mock the connection pool and clients
        mock_pool = Mock()
        mock_clients = {name: Mock() for name in service_names}
        mock_pool.get_client = AsyncMock(side_effect=lambda: mock_clients[service_names[0]])
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            # Create and initialize a fresh container
            container = ServiceContainer()
            await container.initialize()
            
            try:
                # Property: Same service instance should be returned across multiple requests
                service_instances = {}
                
                for request_num in range(request_count):
                    for service_name in service_names:
                        # Get service instance (simulating a request)
                        service_instance = container.get_service(service_name)
                        
                        if service_name not in service_instances:
                            # First time seeing this service - store the instance
                            service_instances[service_name] = service_instance
                        else:
                            # Should be the exact same instance (singleton behavior)
                            assert service_instance is service_instances[service_name], (
                                f"Service '{service_name}' returned different instance on request {request_num + 1}. "
                                f"Expected singleton behavior but got new instance."
                            )
                
                # Verify we tested the expected number of service calls
                total_calls = len(service_names) * request_count
                assert total_calls >= 2, "Should have made at least 2 service calls to test reuse"
                
            finally:
                await container.shutdown()
    
    @given(
        concurrent_requests=st.integers(min_value=2, max_value=8),
        service_name=st.sampled_from(['exercise', 'template', 'session', 'set', 'progress', 'auth'])
    )
    @settings(max_examples=15, deadline=5000)
    @pytest.mark.asyncio
    async def test_service_reuse_under_concurrent_access(
        self, 
        concurrent_requests: int, 
        service_name: str
    ):
        """
        Property: For any number of concurrent requests to the same service,
        all requests should receive the same service instance.
        
        **Feature: api-performance-optimization, Property 9: Service reuse across requests**
        **Validates: Requirements 13.2**
        """
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            container = ServiceContainer()
            await container.initialize()
            
            try:
                # Property: Concurrent access should return same instance
                async def get_service_instance():
                    return container.get_service(service_name)
                
                # Make concurrent requests for the same service
                tasks = [get_service_instance() for _ in range(concurrent_requests)]
                service_instances = await asyncio.gather(*tasks)
                
                # All instances should be the same object
                first_instance = service_instances[0]
                for i, instance in enumerate(service_instances[1:], 1):
                    assert instance is first_instance, (
                        f"Concurrent request {i + 1} for '{service_name}' returned different instance. "
                        f"Expected all concurrent requests to get same singleton instance."
                    )
                
            finally:
                await container.shutdown()
    
    @pytest.mark.asyncio
    async def test_dependency_injection_returns_same_instances(self):
        """
        Test that FastAPI dependency injection functions return the same service instances.
        
        **Feature: api-performance-optimization, Property 9: Service reuse across requests**
        **Validates: Requirements 13.2**
        """
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            # Initialize the global container
            await initialize_service_container()
            
            try:
                # Test that dependency functions return same instances
                exercise_service_1 = get_exercise_service()
                exercise_service_2 = get_exercise_service()
                assert exercise_service_1 is exercise_service_2, (
                    "Exercise service dependency should return same instance"
                )
                
                template_service_1 = get_template_service()
                template_service_2 = get_template_service()
                assert template_service_1 is template_service_2, (
                    "Template service dependency should return same instance"
                )
                
                session_service_1 = get_session_service()
                session_service_2 = get_session_service()
                assert session_service_1 is session_service_2, (
                    "Session service dependency should return same instance"
                )
                
            finally:
                # Clean up global container
                from app.services.container import shutdown_service_container
                await shutdown_service_container()


class TestNoSynchronousClientCreation:
    """
    Property tests for ensuring no synchronous client creation in handlers.
    
    **Feature: api-performance-optimization, Property 10: No synchronous client creation in handlers**
    **Validates: Requirements 12.4**
    
    Tests that no synchronous Supabase client creation occurs during request processing,
    ensuring all clients come from the pre-initialized pool.
    """
    
    @given(
        service_names=st.lists(
            st.sampled_from(['exercise', 'template', 'session', 'set', 'progress', 'auth']),
            min_size=1,
            max_size=6,
            unique=True
        ),
        operations_per_service=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=20, deadline=5000)
    @pytest.mark.asyncio
    async def test_no_sync_client_creation_during_service_access(
        self, 
        service_names: List[str], 
        operations_per_service: int
    ):
        """
        Property: For any set of services and any number of operations,
        no synchronous client creation should occur when accessing services.
        
        **Feature: api-performance-optimization, Property 10: No synchronous client creation in handlers**
        **Validates: Requirements 12.4**
        """
        # Track calls to create_client to ensure it's not called during service access
        create_client_calls = []
        
        def mock_create_client(*args, **kwargs):
            create_client_calls.append((args, kwargs))
            return Mock()
        
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            with patch('app.database.connection_pool.create_client', side_effect=mock_create_client):
                # Initialize container (this may create clients, which is allowed)
                container = ServiceContainer()
                await container.initialize()
                
                # Clear the call log after initialization
                create_client_calls.clear()
                
                try:
                    # Property: No client creation should occur during service access
                    for _ in range(operations_per_service):
                        for service_name in service_names:
                            # Access service (simulating request handler behavior)
                            service = container.get_service(service_name)
                            
                            # Verify service is not None
                            assert service is not None, f"Service '{service_name}' should not be None"
                    
                    # Property: No synchronous client creation should have occurred
                    assert len(create_client_calls) == 0, (
                        f"Synchronous client creation detected during service access. "
                        f"Found {len(create_client_calls)} calls to create_client: {create_client_calls}. "
                        f"All clients should come from pre-initialized pool."
                    )
                    
                finally:
                    await container.shutdown()
    
    @given(
        concurrent_operations=st.integers(min_value=2, max_value=10),
        service_name=st.sampled_from(['exercise', 'template', 'session', 'set', 'progress', 'auth'])
    )
    @settings(max_examples=15, deadline=5000)
    @pytest.mark.asyncio
    async def test_no_sync_client_creation_under_concurrent_load(
        self, 
        concurrent_operations: int, 
        service_name: str
    ):
        """
        Property: For any number of concurrent service accesses,
        no synchronous client creation should occur.
        
        **Feature: api-performance-optimization, Property 10: No synchronous client creation in handlers**
        **Validates: Requirements 12.4**
        """
        create_client_calls = []
        
        def mock_create_client(*args, **kwargs):
            create_client_calls.append((time.time(), args, kwargs))
            return Mock()
        
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            with patch('app.database.connection_pool.create_client', side_effect=mock_create_client):
                container = ServiceContainer()
                await container.initialize()
                
                # Clear initialization calls
                create_client_calls.clear()
                
                try:
                    # Property: Concurrent access should not trigger client creation
                    async def access_service():
                        return container.get_service(service_name)
                    
                    # Make concurrent service accesses
                    tasks = [access_service() for _ in range(concurrent_operations)]
                    services = await asyncio.gather(*tasks)
                    
                    # Verify all services were returned
                    assert len(services) == concurrent_operations
                    for service in services:
                        assert service is not None
                    
                    # Property: No client creation during concurrent access
                    assert len(create_client_calls) == 0, (
                        f"Synchronous client creation detected during concurrent access. "
                        f"Found {len(create_client_calls)} calls to create_client during operations. "
                        f"All clients should come from pre-initialized pool."
                    )
                    
                finally:
                    await container.shutdown()
    
    @pytest.mark.asyncio
    async def test_dependency_injection_uses_pooled_clients(self):
        """
        Test that FastAPI dependency injection uses pre-initialized services with pooled clients.
        
        **Feature: api-performance-optimization, Property 10: No synchronous client creation in handlers**
        **Validates: Requirements 12.4**
        """
        create_client_calls = []
        
        def mock_create_client(*args, **kwargs):
            create_client_calls.append((time.time(), args, kwargs))
            return Mock()
        
        mock_pool = Mock()
        mock_client = Mock()
        mock_pool.get_client = AsyncMock(return_value=mock_client)
        
        with patch('app.services.container.get_connection_pool', return_value=mock_pool):
            with patch('app.database.connection_pool.create_client', side_effect=mock_create_client):
                # Initialize global container
                await initialize_service_container()
                
                # Clear initialization calls
                create_client_calls.clear()
                
                try:
                    # Test dependency injection functions (simulating FastAPI request handlers)
                    exercise_service = get_exercise_service()
                    template_service = get_template_service()
                    session_service = get_session_service()
                    set_service = get_set_service()
                    progress_service = get_progress_service()
                    auth_service = get_auth_service()
                    
                    # Verify services are returned
                    services = [exercise_service, template_service, session_service, 
                              set_service, progress_service, auth_service]
                    for service in services:
                        assert service is not None, "Dependency injection should return valid service"
                    
                    # Property: No client creation during dependency injection
                    assert len(create_client_calls) == 0, (
                        f"Synchronous client creation detected in dependency injection. "
                        f"Found {len(create_client_calls)} calls to create_client. "
                        f"Dependencies should use pre-initialized services with pooled clients."
                    )
                    
                finally:
                    from app.services.container import shutdown_service_container
                    await shutdown_service_container()


class TestIntegrationProperties:
    """
    Integration property tests that combine multiple optimization aspects.
    
    These tests verify that the optimizations work together correctly and
    maintain their properties under realistic usage patterns.
    """
    
    @given(
        min_connections=st.integers(min_value=3, max_value=8),
        service_requests=st.integers(min_value=5, max_value=15)
    )
    @settings(max_examples=10, deadline=10000)
    @pytest.mark.asyncio
    async def test_end_to_end_optimization_properties(
        self, 
        min_connections: int, 
        service_requests: int
    ):
        """
        Property: End-to-end test that all optimizations work together correctly.
        
        Tests that:
        1. Pool pre-warming provides immediate client availability
        2. Services are reused across requests
        3. No synchronous client creation occurs during operations
        
        **Feature: api-performance-optimization, Property 8, 9, 10**
        **Validates: Requirements 11.1, 13.2, 12.4**
        """
        create_client_calls = []
        
        def mock_create_client(*args, **kwargs):
            create_client_calls.append((time.time(), args, kwargs))
            return Mock()
        
        mock_settings = Mock()
        mock_settings.supabase_url = "https://test.supabase.co"
        mock_settings.supabase_key = "test_key"
        
        with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
            with patch('app.database.connection_pool.create_client', side_effect=mock_create_client):
                # Initialize connection pool with enough connections for both pre-warming and services
                # Services need ~7 clients, so we need more than min_connections
                total_pool_size = min_connections + 10  # Ensure enough for both pre-warming and services
                pool = ConnectionPool(max_connections=total_pool_size)
                await pool.initialize(min_connections=min_connections)
                
                # Verify initial pre-warming worked
                initial_stats = await pool.get_pool_stats()
                assert initial_stats['available'] >= min_connections, (
                    f"Pool should have {min_connections} pre-warmed connections initially, "
                    f"but has {initial_stats['available']}"
                )
                
                # Initialize service container
                with patch('app.services.container.get_connection_pool', return_value=pool):
                    container = ServiceContainer()
                    await container.initialize()
                    
                    # Clear initialization calls
                    initialization_calls = len(create_client_calls)
                    create_client_calls.clear()
                    
                    try:
                        # Property 1: Pool should still have connections available after service initialization
                        # (Services consume some connections, but pool should have been sized appropriately)
                        stats = await pool.get_pool_stats()
                        total_connections = stats['available'] + stats['active']
                        assert total_connections >= min_connections, (
                            f"Pool should have at least {min_connections} total connections "
                            f"(available + active), but has {total_connections}"
                        )
                        
                        # Property 2 & 3: Service reuse and no sync client creation
                        service_names = ['exercise', 'template', 'session']
                        service_instances = {}
                        
                        for request_num in range(service_requests):
                            for service_name in service_names:
                                # Get service (simulating request)
                                start_time = time.time()
                                service = container.get_service(service_name)
                                access_time = (time.time() - start_time) * 1000
                                
                                # Should be very fast (< 10ms) since pre-initialized
                                assert access_time < 10, (
                                    f"Service access took {access_time:.2f}ms, should be < 10ms"
                                )
                                
                                # Should be same instance (reuse)
                                if service_name not in service_instances:
                                    service_instances[service_name] = service
                                else:
                                    assert service is service_instances[service_name], (
                                        f"Service {service_name} not reused on request {request_num}"
                                    )
                        
                        # Property 3: No synchronous client creation during operations
                        assert len(create_client_calls) == 0, (
                            f"Synchronous client creation detected during operations. "
                            f"Found {len(create_client_calls)} calls after {service_requests} requests. "
                            f"All operations should use pre-initialized resources."
                        )
                        
                        # Verify we actually tested something meaningful
                        total_operations = len(service_names) * service_requests
                        assert total_operations >= 5, "Should have performed meaningful number of operations"
                        
                    finally:
                        await container.shutdown()
                        await pool.close_all()