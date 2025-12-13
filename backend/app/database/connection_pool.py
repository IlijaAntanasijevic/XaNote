"""
Connection pool for managing reusable Supabase client connections.

This module implements a connection pool to reduce the overhead of creating
new Supabase clients for each request. Clients are reused from the pool when
available, improving performance by avoiding connection setup costs.

The pool supports pre-warming to eliminate first-request latency by creating
clients during application startup.

Features:
- Background maintenance task to maintain minimum pool size
- Health checks for pool status monitoring
- Pool utilization and wait time tracking
- Periodic statistics logging for debugging
"""
import asyncio
import time
import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from supabase import create_client, Client
from app.config import get_settings

logger = logging.getLogger(__name__)


class ConnectionPoolExhausted(Exception):
    """Exception raised when the connection pool is exhausted and no connections are available."""
    pass


@dataclass
class PoolHealth:
    """Health status of the connection pool."""
    is_healthy: bool
    available_connections: int
    active_connections: int
    max_connections: int
    maintenance_running: bool
    total_requests: int
    failed_requests: int
    average_wait_time_ms: float
    last_maintenance_check: Optional[float]
    issues: List[str]


@dataclass
class PoolMetrics:
    """Detailed metrics for pool monitoring."""
    total_requests: int
    successful_requests: int
    failed_requests: int
    total_wait_time_ms: float
    max_wait_time_ms: float
    min_wait_time_ms: float
    connections_created: int
    connections_reused: int
    maintenance_cycles: int
    last_stats_log: float


class ConnectionPool:
    """
    Manages a pool of Supabase client connections.
    
    The pool maintains a set of reusable client connections up to a maximum size.
    When a client is requested, it's either retrieved from the pool or created new
    if the pool hasn't reached capacity. Clients are returned to the pool after use.
    
    Thread-safe using asyncio locks.
    """
    
    def __init__(self, max_connections: int = 10):
        """
        Initialize the connection pool.
        
        Args:
            max_connections: Maximum number of connections in the pool (default: 10)
        """
        self._pool: List[Dict[str, any]] = []  # Available connections
        self._active: Dict[int, Dict[str, any]] = {}  # Active connections (id -> connection info)
        self._max_connections = max_connections
        self._lock = asyncio.Lock()
        self._connection_counter = 0
        self._settings = get_settings()
        self._initialized = False
        self._maintenance_task: Optional[asyncio.Task] = None
        self._stats_task: Optional[asyncio.Task] = None
        self._shutdown_event = asyncio.Event()
        
        # Metrics tracking
        self._metrics = PoolMetrics(
            total_requests=0,
            successful_requests=0,
            failed_requests=0,
            total_wait_time_ms=0.0,
            max_wait_time_ms=0.0,
            min_wait_time_ms=float('inf'),
            connections_created=0,
            connections_reused=0,
            maintenance_cycles=0,
            last_stats_log=time.time()
        )
        self._last_maintenance_check: Optional[float] = None
    
    async def get_client(self, access_token: Optional[str] = None) -> Client:
        """
        Get a client from the pool or create a new one.
        
        This method attempts to reuse an existing client from the pool. If no clients
        are available and the pool hasn't reached max capacity, a new client is created.
        If the pool is exhausted, waits up to 5 seconds for a connection to become available.
        
        With pre-warming enabled, this method should return immediately on first requests
        since connections are already available in the pool.
        
        Args:
            access_token: Optional JWT access token for RLS-enabled operations
        
        Returns:
            Client: Supabase client instance
            
        Raises:
            ConnectionPoolExhausted: If no connections are available within timeout
        """
        request_start = time.time()
        timeout = 5.0  # 5 second timeout
        
        # Track request metrics
        self._metrics.total_requests += 1
        
        try:
            while time.time() - request_start < timeout:
                async with self._lock:
                    # Try to reuse a client from the pool (should be immediate with pre-warming)
                    if self._pool:
                        conn_info = self._pool.pop()
                        client = conn_info['client']
                        conn_id = conn_info['id']
                        
                        # Update access token if provided
                        if access_token:
                            client.postgrest.auth(access_token)
                        
                        # Move to active connections
                        self._active[conn_id] = {
                            'client': client,
                            'id': conn_id,
                            'acquired_at': time.time()
                        }
                        
                        # Track successful reuse
                        wait_time_ms = (time.time() - request_start) * 1000
                        self._update_wait_time_metrics(wait_time_ms)
                        self._metrics.successful_requests += 1
                        self._metrics.connections_reused += 1
                        
                        return client
                    
                    # Create new client if under max capacity (fallback for non-pre-warmed pools)
                    elif len(self._active) < self._max_connections:
                        client = self._create_client(access_token)
                        conn_id = self._connection_counter
                        self._connection_counter += 1
                        
                        # Track as active
                        self._active[conn_id] = {
                            'client': client,
                            'id': conn_id,
                            'acquired_at': time.time()
                        }
                        
                        # Track successful creation
                        wait_time_ms = (time.time() - request_start) * 1000
                        self._update_wait_time_metrics(wait_time_ms)
                        self._metrics.successful_requests += 1
                        self._metrics.connections_created += 1
                        
                        return client
                
                # Pool is exhausted, wait a bit before retrying
                await asyncio.sleep(0.1)
            
            # Timeout reached - track failed request
            self._metrics.failed_requests += 1
            wait_time_ms = (time.time() - request_start) * 1000
            self._update_wait_time_metrics(wait_time_ms)
            
            raise ConnectionPoolExhausted(
                f"No connections available after {timeout}s. "
                f"Pool size: {self._max_connections}, Active: {len(self._active)}, "
                f"Available: {len(self._pool)}"
            )
            
        except Exception as e:
            # Track failed request for any other exception
            if not isinstance(e, ConnectionPoolExhausted):
                self._metrics.failed_requests += 1
                wait_time_ms = (time.time() - request_start) * 1000
                self._update_wait_time_metrics(wait_time_ms)
            raise
    
    async def return_client(self, client: Client) -> None:
        """
        Return a client to the pool for reuse.
        
        The client is moved from active connections back to the available pool,
        making it available for future requests.
        
        Args:
            client: Supabase client to return to the pool
        """
        async with self._lock:
            # Find the connection ID for this client
            conn_id = None
            for cid, conn_info in self._active.items():
                if conn_info['client'] is client:
                    conn_id = cid
                    break
            
            if conn_id is not None:
                # Move from active to pool
                conn_info = self._active.pop(conn_id)
                self._pool.append({
                    'client': client,
                    'id': conn_id
                })
    
    def _create_client(self, access_token: Optional[str] = None) -> Client:
        """
        Create a new Supabase client instance.
        
        Args:
            access_token: Optional JWT access token for RLS-enabled operations
        
        Returns:
            Client: New Supabase client instance
        """
        client = create_client(self._settings.supabase_url, self._settings.supabase_key)
        
        # If access token is provided, set it for RLS policies
        if access_token:
            client.postgrest.auth(access_token)
        
        return client
    
    def _update_wait_time_metrics(self, wait_time_ms: float) -> None:
        """Update wait time metrics with new measurement."""
        self._metrics.total_wait_time_ms += wait_time_ms
        self._metrics.max_wait_time_ms = max(self._metrics.max_wait_time_ms, wait_time_ms)
        if self._metrics.min_wait_time_ms == float('inf'):
            self._metrics.min_wait_time_ms = wait_time_ms
        else:
            self._metrics.min_wait_time_ms = min(self._metrics.min_wait_time_ms, wait_time_ms)

    async def get_pool_stats(self) -> Dict[str, Any]:
        """
        Get current pool statistics.
        
        Returns:
            Dict containing pool statistics:
                - available: Number of clients in the pool
                - active: Number of active clients
                - max_connections: Maximum pool size
                - utilization_percent: Pool utilization percentage
                - total_connections: Total connections (active + available)
        """
        async with self._lock:
            available = len(self._pool)
            active = len(self._active)
            total = available + active
            utilization = (active / self._max_connections * 100) if self._max_connections > 0 else 0
            
            return {
                'available': available,
                'active': active,
                'max_connections': self._max_connections,
                'total_connections': total,
                'utilization_percent': round(utilization, 2)
            }

    async def get_pool_metrics(self) -> Dict[str, Any]:
        """
        Get detailed pool metrics for monitoring.
        
        Returns:
            Dict containing detailed metrics including wait times, success rates, etc.
        """
        async with self._lock:
            avg_wait_time = (
                self._metrics.total_wait_time_ms / self._metrics.total_requests
                if self._metrics.total_requests > 0 else 0
            )
            
            success_rate = (
                self._metrics.successful_requests / self._metrics.total_requests * 100
                if self._metrics.total_requests > 0 else 100
            )
            
            return {
                'total_requests': self._metrics.total_requests,
                'successful_requests': self._metrics.successful_requests,
                'failed_requests': self._metrics.failed_requests,
                'success_rate_percent': round(success_rate, 2),
                'average_wait_time_ms': round(avg_wait_time, 2),
                'max_wait_time_ms': round(self._metrics.max_wait_time_ms, 2),
                'min_wait_time_ms': round(self._metrics.min_wait_time_ms, 2) if self._metrics.min_wait_time_ms != float('inf') else 0,
                'connections_created': self._metrics.connections_created,
                'connections_reused': self._metrics.connections_reused,
                'maintenance_cycles': self._metrics.maintenance_cycles,
                'reuse_rate_percent': round(
                    self._metrics.connections_reused / max(self._metrics.total_requests, 1) * 100, 2
                )
            }

    async def get_pool_health(self) -> PoolHealth:
        """
        Get comprehensive health status of the connection pool.
        
        Returns:
            PoolHealth object with detailed health information
        """
        stats = await self.get_pool_stats()
        metrics = await self.get_pool_metrics()
        
        issues = []
        is_healthy = True
        
        # Check for health issues
        if stats['available'] == 0 and stats['active'] >= self._max_connections:
            issues.append("Pool exhausted - no available connections")
            is_healthy = False
        
        if metrics['success_rate_percent'] < 95:
            issues.append(f"Low success rate: {metrics['success_rate_percent']}%")
            is_healthy = False
        
        if metrics['average_wait_time_ms'] > 1000:  # 1 second
            issues.append(f"High average wait time: {metrics['average_wait_time_ms']}ms")
            is_healthy = False
        
        if not self._initialized:
            issues.append("Pool not initialized")
            is_healthy = False
        
        maintenance_running = (
            self._maintenance_task is not None and 
            not self._maintenance_task.done()
        )
        
        if self._initialized and not maintenance_running:
            issues.append("Maintenance task not running")
            is_healthy = False
        
        return PoolHealth(
            is_healthy=is_healthy,
            available_connections=stats['available'],
            active_connections=stats['active'],
            max_connections=stats['max_connections'],
            maintenance_running=maintenance_running,
            total_requests=metrics['total_requests'],
            failed_requests=metrics['failed_requests'],
            average_wait_time_ms=metrics['average_wait_time_ms'],
            last_maintenance_check=self._last_maintenance_check,
            issues=issues
        )
    
    async def initialize(self, min_connections: int = 3) -> None:
        """
        Pre-warm the connection pool with minimum connections.
        
        Creates the specified number of connections during startup to eliminate
        first-request latency. Also starts the background maintenance task.
        
        Args:
            min_connections: Number of connections to pre-create (default: 3)
        """
        if self._initialized:
            logger.warning("Connection pool already initialized")
            return
        
        logger.info(f"Pre-warming connection pool with {min_connections} connections")
        
        async with self._lock:
            # Pre-create connections
            for i in range(min_connections):
                try:
                    client = self._create_client()
                    conn_id = self._connection_counter
                    self._connection_counter += 1
                    
                    self._pool.append({
                        'client': client,
                        'id': conn_id
                    })
                    logger.debug(f"Pre-warmed connection {i + 1}/{min_connections}")
                except Exception as e:
                    logger.error(f"Failed to pre-warm connection {i + 1}: {e}")
                    # Continue with other connections even if one fails
        
        # Start background maintenance task
        self._maintenance_task = asyncio.create_task(self._maintain_minimum_size())
        
        # Start background statistics logging task
        self._stats_task = asyncio.create_task(self._log_pool_statistics())
        
        self._initialized = True
        
        stats = await self.get_pool_stats()
        logger.info(f"Connection pool initialized: {stats['available']} connections available")
    
    async def _maintain_minimum_size(self, min_size: int = 2) -> None:
        """
        Background task to maintain minimum pool size.
        
        Runs continuously to ensure the pool always has at least the minimum
        number of connections available. Checks every 30 seconds.
        
        Args:
            min_size: Minimum number of connections to maintain (default: 2)
        """
        logger.info(f"Starting connection pool maintenance (min_size: {min_size})")
        
        while not self._shutdown_event.is_set():
            try:
                self._last_maintenance_check = time.time()
                self._metrics.maintenance_cycles += 1
                
                stats = await self.get_pool_stats()
                available = stats['available']
                
                if available < min_size:
                    needed = min_size - available
                    logger.info(f"Pool below minimum size ({available} < {min_size}), creating {needed} connections")
                    
                    async with self._lock:
                        for i in range(needed):
                            # Only create if we haven't exceeded max connections
                            total_connections = len(self._pool) + len(self._active)
                            if total_connections >= self._max_connections:
                                logger.warning(f"Cannot create more connections: at max capacity ({self._max_connections})")
                                break
                            
                            try:
                                client = self._create_client()
                                conn_id = self._connection_counter
                                self._connection_counter += 1
                                
                                self._pool.append({
                                    'client': client,
                                    'id': conn_id
                                })
                                logger.debug(f"Created maintenance connection {i + 1}/{needed}")
                            except Exception as e:
                                logger.error(f"Failed to create maintenance connection: {e}")
                
                # Wait 30 seconds before next check, or until shutdown
                try:
                    await asyncio.wait_for(self._shutdown_event.wait(), timeout=30.0)
                    break  # Shutdown requested
                except asyncio.TimeoutError:
                    continue  # Normal timeout, continue maintenance
                    
            except Exception as e:
                logger.error(f"Error in connection pool maintenance: {e}")
                # Wait before retrying
                try:
                    await asyncio.wait_for(self._shutdown_event.wait(), timeout=10.0)
                    break
                except asyncio.TimeoutError:
                    continue
        
        logger.info("Connection pool maintenance stopped")

    async def _log_pool_statistics(self) -> None:
        """
        Background task to periodically log pool statistics for debugging.
        
        Logs detailed pool metrics every 5 minutes to help with monitoring
        and debugging performance issues.
        """
        logger.info("Starting pool statistics logging task")
        
        while not self._shutdown_event.is_set():
            try:
                # Wait 5 minutes before logging, or until shutdown
                try:
                    await asyncio.wait_for(self._shutdown_event.wait(), timeout=300.0)
                    break  # Shutdown requested
                except asyncio.TimeoutError:
                    pass  # Normal timeout, continue logging
                
                # Log detailed statistics
                stats = await self.get_pool_stats()
                metrics = await self.get_pool_metrics()
                
                logger.info(
                    f"Pool Statistics - "
                    f"Available: {stats['available']}, "
                    f"Active: {stats['active']}, "
                    f"Utilization: {stats['utilization_percent']}%, "
                    f"Total Requests: {metrics['total_requests']}, "
                    f"Success Rate: {metrics['success_rate_percent']}%, "
                    f"Avg Wait: {metrics['average_wait_time_ms']}ms, "
                    f"Reuse Rate: {metrics['reuse_rate_percent']}%, "
                    f"Maintenance Cycles: {metrics['maintenance_cycles']}"
                )
                
                # Log warning if performance is degraded
                if metrics['success_rate_percent'] < 95:
                    logger.warning(f"Pool performance degraded - Success rate: {metrics['success_rate_percent']}%")
                
                if metrics['average_wait_time_ms'] > 500:
                    logger.warning(f"High pool wait times - Average: {metrics['average_wait_time_ms']}ms")
                
                if stats['utilization_percent'] > 80:
                    logger.warning(f"High pool utilization - {stats['utilization_percent']}%")
                
                self._metrics.last_stats_log = time.time()
                    
            except Exception as e:
                logger.error(f"Error in pool statistics logging: {e}")
                # Wait before retrying
                try:
                    await asyncio.wait_for(self._shutdown_event.wait(), timeout=60.0)
                    break
                except asyncio.TimeoutError:
                    continue
        
        logger.info("Pool statistics logging stopped")
    
    async def close_all(self) -> None:
        """
        Close all connections in the pool and stop maintenance.
        
        This should be called during application shutdown to clean up resources.
        """
        logger.info("Shutting down connection pool")
        
        # Signal shutdown to maintenance task
        self._shutdown_event.set()
        
        # Wait for background tasks to finish
        tasks_to_wait = []
        if self._maintenance_task and not self._maintenance_task.done():
            tasks_to_wait.append(self._maintenance_task)
        if self._stats_task and not self._stats_task.done():
            tasks_to_wait.append(self._stats_task)
        
        if tasks_to_wait:
            try:
                await asyncio.wait_for(asyncio.gather(*tasks_to_wait, return_exceptions=True), timeout=5.0)
            except asyncio.TimeoutError:
                logger.warning("Background tasks did not stop within timeout, cancelling")
                for task in tasks_to_wait:
                    if not task.done():
                        task.cancel()
        
        async with self._lock:
            self._pool.clear()
            self._active.clear()
            self._initialized = False
        
        logger.info("Connection pool shutdown complete")


# Global connection pool instance
_connection_pool: Optional[ConnectionPool] = None


def get_connection_pool() -> ConnectionPool:
    """
    Get the global connection pool instance.
    
    Creates the pool on first access (lazy initialization).
    Note: Call initialize() on the pool during application startup for pre-warming.
    
    Returns:
        ConnectionPool: Global connection pool instance
    """
    global _connection_pool
    if _connection_pool is None:
        _connection_pool = ConnectionPool(max_connections=10)
    return _connection_pool


async def initialize_connection_pool(min_connections: int = 3) -> ConnectionPool:
    """
    Initialize and pre-warm the global connection pool.
    
    This should be called during application startup to pre-create connections
    and start the background maintenance task.
    
    Args:
        min_connections: Number of connections to pre-create (default: 3)
    
    Returns:
        ConnectionPool: The initialized connection pool instance
    """
    pool = get_connection_pool()
    await pool.initialize(min_connections)
    return pool
