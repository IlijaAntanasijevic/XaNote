"""
Tests for connection pool functionality.
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock
from app.database.connection_pool import ConnectionPool, ConnectionPoolExhausted


@pytest.fixture
def mock_settings():
    """Mock settings for testing."""
    settings = Mock()
    settings.supabase_url = "https://test.supabase.co"
    settings.supabase_key = "test_key"
    return settings


@pytest.fixture
def mock_client():
    """Mock Supabase client for testing."""
    client = Mock()
    client.postgrest = Mock()
    client.postgrest.auth = Mock()
    return client


@pytest.mark.asyncio
async def test_connection_pool_initialization(mock_settings):
    """Test that connection pool initializes correctly."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        pool = ConnectionPool(max_connections=5)
        
        assert pool._max_connections == 5
        assert len(pool._pool) == 0
        assert len(pool._active) == 0


@pytest.mark.asyncio
async def test_get_client_creates_new_when_pool_empty(mock_settings, mock_client):
    """Test that get_client creates a new client when pool is empty."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            client = await pool.get_client()
            
            assert client == mock_client
            assert len(pool._active) == 1
            assert len(pool._pool) == 0


@pytest.mark.asyncio
async def test_return_client_moves_to_pool(mock_settings, mock_client):
    """Test that return_client moves client back to pool."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Get a client
            client = await pool.get_client()
            assert len(pool._active) == 1
            assert len(pool._pool) == 0
            
            # Return the client
            await pool.return_client(client)
            assert len(pool._active) == 0
            assert len(pool._pool) == 1


@pytest.mark.asyncio
async def test_get_client_reuses_from_pool(mock_settings, mock_client):
    """Test that get_client reuses clients from pool."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Get and return a client
            client1 = await pool.get_client()
            await pool.return_client(client1)
            
            # Get another client - should reuse
            client2 = await pool.get_client()
            
            assert client1 == client2
            assert len(pool._active) == 1
            assert len(pool._pool) == 0


@pytest.mark.asyncio
async def test_pool_respects_max_connections(mock_settings, mock_client):
    """Test that pool respects max connection limit."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=2)
            
            # Get max connections
            client1 = await pool.get_client()
            client2 = await pool.get_client()
            
            assert len(pool._active) == 2
            
            # Try to get another - should timeout
            with pytest.raises(ConnectionPoolExhausted):
                await pool.get_client()


@pytest.mark.asyncio
async def test_get_pool_stats(mock_settings, mock_client):
    """Test that get_pool_stats returns correct statistics."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Initial stats
            stats = await pool.get_pool_stats()
            assert stats['available'] == 0
            assert stats['active'] == 0
            assert stats['max_connections'] == 5
            
            # Get a client
            client = await pool.get_client()
            stats = await pool.get_pool_stats()
            assert stats['available'] == 0
            assert stats['active'] == 1
            
            # Return the client
            await pool.return_client(client)
            stats = await pool.get_pool_stats()
            assert stats['available'] == 1
            assert stats['active'] == 0


@pytest.mark.asyncio
async def test_close_all_clears_pool(mock_settings, mock_client):
    """Test that close_all clears all connections."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Get and return some clients
            client1 = await pool.get_client()
            client2 = await pool.get_client()
            await pool.return_client(client1)
            
            # Close all
            await pool.close_all()
            
            assert len(pool._pool) == 0
            assert len(pool._active) == 0


@pytest.mark.asyncio
async def test_client_with_access_token(mock_settings, mock_client):
    """Test that access token is properly set on client."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            access_token = "test_token_123"
            client = await pool.get_client(access_token=access_token)
            
            # Verify auth was called with token
            mock_client.postgrest.auth.assert_called_once_with(access_token)


@pytest.mark.asyncio
async def test_initialize_pre_warms_connections(mock_settings):
    """Test that initialize() pre-creates the specified number of connections."""
    mock_clients = [Mock() for _ in range(3)]
    
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', side_effect=mock_clients):
            pool = ConnectionPool(max_connections=5)
            
            # Initialize with 3 connections
            await pool.initialize(min_connections=3)
            
            # Should have 3 connections in pool
            stats = await pool.get_pool_stats()
            assert stats['available'] == 3
            assert stats['active'] == 0
            assert pool._initialized is True


@pytest.mark.asyncio
async def test_initialize_starts_maintenance_task(mock_settings, mock_client):
    """Test that initialize() starts the background maintenance task."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            await pool.initialize(min_connections=2)
            
            # Maintenance task should be running
            assert pool._maintenance_task is not None
            assert not pool._maintenance_task.done()
            
            # Clean up
            await pool.close_all()


@pytest.mark.asyncio
async def test_initialize_only_once(mock_settings, mock_client):
    """Test that initialize() can only be called once."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # First initialization
            await pool.initialize(min_connections=2)
            stats1 = await pool.get_pool_stats()
            
            # Second initialization should not create more connections
            await pool.initialize(min_connections=3)
            stats2 = await pool.get_pool_stats()
            
            assert stats1['available'] == stats2['available']
            
            # Clean up
            await pool.close_all()


@pytest.mark.asyncio
async def test_get_client_immediate_with_pre_warming(mock_settings):
    """Test that get_client returns immediately when pool is pre-warmed."""
    mock_clients = [Mock() for _ in range(3)]
    
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', side_effect=mock_clients):
            pool = ConnectionPool(max_connections=5)
            
            # Pre-warm the pool
            await pool.initialize(min_connections=3)
            
            # Getting a client should be immediate (no new client creation)
            client = await pool.get_client()
            
            # Should have gotten one of the pre-warmed clients
            assert client in mock_clients
            stats = await pool.get_pool_stats()
            assert stats['available'] == 2  # One less in pool
            assert stats['active'] == 1     # One active
            
            # Clean up
            await pool.close_all()


@pytest.mark.asyncio
async def test_maintenance_task_creates_connections_when_below_minimum(mock_settings):
    """Test that maintenance task creates connections when below minimum."""
    mock_clients = [Mock() for _ in range(5)]
    
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', side_effect=mock_clients):
            pool = ConnectionPool(max_connections=5)
            
            # Initialize with 1 connection (below minimum of 2)
            await pool.initialize(min_connections=1)
            
            # Wait a short time for maintenance task to run
            await asyncio.sleep(0.1)
            
            # Should have created additional connections to reach minimum
            stats = await pool.get_pool_stats()
            assert stats['available'] >= 2
            
            # Clean up
            await pool.close_all()


@pytest.mark.asyncio
async def test_close_all_stops_maintenance_task(mock_settings, mock_client):
    """Test that close_all() stops the maintenance task."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            await pool.initialize(min_connections=2)
            maintenance_task = pool._maintenance_task
            stats_task = pool._stats_task
            
            # Close all should stop both background tasks
            await pool.close_all()
            
            # Tasks should be done
            assert maintenance_task.done() or maintenance_task.cancelled()
            assert stats_task.done() or stats_task.cancelled()
            assert pool._initialized is False


@pytest.mark.asyncio
async def test_get_pool_metrics_tracks_requests(mock_settings, mock_client):
    """Test that pool metrics track request statistics."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Get initial metrics
            metrics = await pool.get_pool_metrics()
            assert metrics['total_requests'] == 0
            assert metrics['successful_requests'] == 0
            assert metrics['failed_requests'] == 0
            
            # Make some requests
            client1 = await pool.get_client()
            client2 = await pool.get_client()
            
            # Check updated metrics
            metrics = await pool.get_pool_metrics()
            assert metrics['total_requests'] == 2
            assert metrics['successful_requests'] == 2
            assert metrics['failed_requests'] == 0
            assert metrics['connections_created'] == 2
            assert metrics['connections_reused'] == 0


@pytest.mark.asyncio
async def test_get_pool_metrics_tracks_reuse(mock_settings, mock_client):
    """Test that pool metrics track connection reuse."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Get and return a client
            client = await pool.get_client()
            await pool.return_client(client)
            
            # Get another client (should reuse)
            client2 = await pool.get_client()
            
            metrics = await pool.get_pool_metrics()
            assert metrics['total_requests'] == 2
            assert metrics['connections_created'] == 1
            assert metrics['connections_reused'] == 1
            assert metrics['reuse_rate_percent'] == 50.0


@pytest.mark.asyncio
async def test_get_pool_metrics_tracks_wait_times(mock_settings, mock_client):
    """Test that pool metrics track wait times."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Make a request
            client = await pool.get_client()
            
            metrics = await pool.get_pool_metrics()
            assert metrics['average_wait_time_ms'] >= 0
            assert metrics['max_wait_time_ms'] >= 0
            assert metrics['min_wait_time_ms'] >= 0


@pytest.mark.asyncio
async def test_get_pool_health_healthy_state(mock_settings, mock_client):
    """Test that pool health reports healthy state correctly."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Initialize pool
            await pool.initialize(min_connections=2)
            
            health = await pool.get_pool_health()
            assert health.is_healthy is True
            assert health.available_connections == 2
            assert health.active_connections == 0
            assert health.max_connections == 5
            assert health.maintenance_running is True
            assert len(health.issues) == 0
            
            # Clean up
            await pool.close_all()


@pytest.mark.asyncio
async def test_get_pool_health_unhealthy_state(mock_settings, mock_client):
    """Test that pool health reports unhealthy state correctly."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=2)
            
            # Fill the pool completely
            client1 = await pool.get_client()
            client2 = await pool.get_client()
            
            health = await pool.get_pool_health()
            assert health.is_healthy is False
            assert "Pool exhausted" in str(health.issues)
            assert health.available_connections == 0
            assert health.active_connections == 2


@pytest.mark.asyncio
async def test_get_pool_health_not_initialized(mock_settings):
    """Test that pool health reports not initialized state."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        pool = ConnectionPool(max_connections=5)
        
        health = await pool.get_pool_health()
        assert health.is_healthy is False
        assert "Pool not initialized" in str(health.issues)
        assert health.maintenance_running is False


@pytest.mark.asyncio
async def test_pool_stats_includes_utilization(mock_settings, mock_client):
    """Test that pool stats include utilization percentage."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            # Get some clients
            client1 = await pool.get_client()
            client2 = await pool.get_client()
            
            stats = await pool.get_pool_stats()
            assert stats['utilization_percent'] == 40.0  # 2/5 * 100
            assert stats['total_connections'] == 2


@pytest.mark.asyncio
async def test_initialize_starts_stats_logging_task(mock_settings, mock_client):
    """Test that initialize() starts the statistics logging task."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            await pool.initialize(min_connections=2)
            
            # Both background tasks should be running
            assert pool._maintenance_task is not None
            assert not pool._maintenance_task.done()
            assert pool._stats_task is not None
            assert not pool._stats_task.done()
            
            # Clean up
            await pool.close_all()


@pytest.mark.asyncio
async def test_failed_request_tracking(mock_settings):
    """Test that failed requests are tracked in metrics."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', side_effect=Exception("Connection failed")):
            pool = ConnectionPool(max_connections=2)
            
            # Try to get clients but creation fails
            with pytest.raises(Exception):
                await pool.get_client()
            
            metrics = await pool.get_pool_metrics()
            assert metrics['total_requests'] == 1
            assert metrics['successful_requests'] == 0
            assert metrics['failed_requests'] == 1
            assert metrics['success_rate_percent'] == 0.0


@pytest.mark.asyncio
async def test_maintenance_cycles_tracking(mock_settings, mock_client):
    """Test that maintenance cycles are tracked in metrics."""
    with patch('app.database.connection_pool.get_settings', return_value=mock_settings):
        with patch('app.database.connection_pool.create_client', return_value=mock_client):
            pool = ConnectionPool(max_connections=5)
            
            await pool.initialize(min_connections=2)
            
            # Wait for at least one maintenance cycle
            await asyncio.sleep(0.1)
            
            metrics = await pool.get_pool_metrics()
            assert metrics['maintenance_cycles'] >= 1
            
            # Clean up
            await pool.close_all()
