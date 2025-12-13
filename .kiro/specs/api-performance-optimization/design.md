# API Performance Optimization Design

## Overview

This design addresses critical performance issues in the gym tracker API that cause 1.8-2.5 second response times for simple CRUD operations with minimal data (10-20 rows). The root causes are:

1. **Supabase RLS overhead** - Every query validates row-level security policies
2. **Email confirmation check on login** - Extra database query using admin client
3. **Missing database indexes** - Queries perform full table scans
4. **N+1 query patterns** - Loops making individual queries instead of batching
5. **No connection pooling** - Creating new Supabase clients for each request
6. **No caching** - Fetching same data repeatedly
7. **Over-fetching data** - Returning unnecessary nested objects

The goal is to reduce API response times to **200-500ms** for most operations.

## Architecture

### Current Architecture Issues

```
Frontend Request
    ↓
API Route (creates new service)
    ↓
Service (creates new Supabase client)
    ↓
Repository (makes query)
    ↓
Supabase (validates RLS, executes query)
    ↓
Response (full nested objects)
```

**Problems:**
- New client creation on every request (connection overhead)
- RLS validation on every query (security overhead)
- No caching layer
- Full object serialization

### Optimized Architecture

```
Frontend Request
    ↓
API Route (reuses service with pooled client)
    ↓
Cache Layer (check for cached data)
    ↓ (cache miss)
Service (uses pooled Supabase client)
    ↓
Repository (optimized batch queries with indexes)
    ↓
Supabase (RLS + indexed queries)
    ↓
Response (minimal field selection)
    ↓
Cache Layer (store result)
```

**Improvements:**
- Connection pooling reduces overhead
- Caching eliminates redundant queries
- Batch queries reduce round trips
- Field selection reduces payload size
- Indexes speed up queries

## Components and Interfaces

### 1. Connection Pool Manager

**Purpose:** Manage reusable Supabase client connections

```python
class ConnectionPool:
    """Manages a pool of Supabase client connections."""
    
    def __init__(self, max_connections: int = 10):
        self._pool: List[Client] = []
        self._max_connections = max_connections
        self._lock = asyncio.Lock()
    
    async def get_client(self, access_token: Optional[str] = None) -> Client:
        """Get a client from the pool or create a new one."""
        pass
    
    async def return_client(self, client: Client) -> None:
        """Return a client to the pool."""
        pass
```

### 2. Cache Manager

**Purpose:** Simple in-memory cache with TTL

```python
class CacheManager:
    """Simple in-memory cache with time-to-live."""
    
    def __init__(self):
        self._cache: Dict[str, Tuple[Any, float]] = {}
        self._default_ttl = 300  # 5 minutes
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired."""
        pass
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache with TTL."""
        pass
    
    def invalidate(self, pattern: str) -> None:
        """Invalidate all keys matching pattern."""
        pass
```

### 3. Optimized Repository Methods

**Purpose:** Batch queries and use indexes

```python
class OptimizedSessionRepository:
    """Optimized session repository with batch queries."""
    
    def get_sessions_with_exercises_batch(
        self, 
        session_ids: List[UUID]
    ) -> Dict[UUID, Dict]:
        """Fetch multiple sessions with exercises in one query."""
        # Use Supabase nested select:
        # .select("*, session_exercises(*, exercises(*), exercise_sets(*))")
        # .in_("id", session_ids)
        pass
```

### 4. Performance Middleware

**Purpose:** Log request timing and slow queries

```python
class PerformanceMiddleware:
    """Middleware to track and log request performance."""
    
    async def __call__(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time
        
        # Log slow requests
        if duration > 0.5:
            logger.warning(f"Slow request: {request.url} took {duration:.2f}s")
        
        # Add timing header
        response.headers["X-Response-Time"] = f"{duration:.3f}s"
        return response
```

## Data Models

### Cache Key Structure

```python
# Format: "{entity_type}:{user_id}:{identifier}"
CACHE_KEYS = {
    "exercises_list": "exercises:{user_id}:all",
    "exercise_detail": "exercises:{user_id}:{exercise_id}",
    "templates_list": "templates:{user_id}:all",
    "template_detail": "templates:{user_id}:{template_id}",
    "session_detail": "sessions:{user_id}:{session_id}",
}
```

### Database Indexes to Add

```sql
-- Email confirmations lookup
CREATE INDEX IF NOT EXISTS idx_email_confirmations_user_confirmed 
ON email_confirmations(user_id, confirmed);

-- Session history queries
CREATE INDEX IF NOT EXISTS idx_workout_sessions_user_started_status 
ON workout_sessions(user_id, started_at DESC, status);

-- Session exercise lookups
CREATE INDEX IF NOT EXISTS idx_session_exercises_session_exercise 
ON session_exercises(session_id, exercise_id);

-- Exercise sets by session exercise (covering index)
CREATE INDEX IF NOT EXISTS idx_exercise_sets_session_exercise_covering 
ON exercise_sets(session_exercise_id, set_number, weight, reps);
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Query count doesn't scale with data size
*For any* request to fetch last workout data, the number of database queries should be constant (not proportional to the number of exercises)
**Validates: Requirements 2.4**

### Property 2: Response nesting depth limit
*For any* API response, the maximum nesting depth should not exceed 2 levels
**Validates: Requirements 4.4**

### Property 3: Field selection in list views
*For any* list endpoint response, only the specified fields should be present (no extra data)
**Validates: Requirements 4.1**

### Property 4: Cache invalidation on modification
*For any* data modification operation (create, update, delete), the relevant cache entries should be invalidated
**Validates: Requirements 6.3**

### Property 5: No SELECT * queries
*For any* database query, the SELECT clause should specify explicit fields (not use *)
**Validates: Requirements 7.1**

### Property 6: Request timing in logs
*For any* API request, the log entry should include the request duration
**Validates: Requirements 10.1**

### Property 7: Error responses include timing
*For any* error response, the response should include timing information
**Validates: Requirements 10.3**

### Property 8: Pre-warmed pool availability
*For any* application startup, the connection pool should have at least 3 pre-warmed clients available
**Validates: Requirements 11.1**

### Property 9: Service reuse across requests
*For any* two consecutive API requests to the same endpoint, the same service instance should be reused
**Validates: Requirements 13.2**

### Property 10: No synchronous client creation in handlers
*For any* API request handler, no synchronous Supabase client creation should occur during request processing
**Validates: Requirements 12.4**

## Error Handling

### Timeout Handling

```python
# Reduce timeout from 30s to 10s
apiClient = axios.create({
    baseURL: API_URL,
    timeout: 10000,  # 10 seconds
})

# Log timeout errors with context
if (error.code === 'ECONNABORTED') {
    logger.error(`Request timeout: ${config.url} after ${config.timeout}ms`);
    return 'Request timed out. The server is taking too long to respond.';
}
```

### Cache Failure Handling

```python
def get_with_cache(key: str, fetch_fn: Callable) -> Any:
    """Get from cache or fetch, handling cache failures gracefully."""
    try:
        cached = cache.get(key)
        if cached is not None:
            return cached
    except Exception as e:
        logger.warning(f"Cache get failed: {e}")
    
    # Fetch from database
    result = fetch_fn()
    
    try:
        cache.set(key, result)
    except Exception as e:
        logger.warning(f"Cache set failed: {e}")
    
    return result
```

### Connection Pool Exhaustion

```python
async def get_client(self, access_token: Optional[str] = None) -> Client:
    """Get client with timeout if pool is exhausted."""
    timeout = 5.0  # 5 second timeout
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        async with self._lock:
            if self._pool:
                return self._pool.pop()
            elif len(self._active) < self._max_connections:
                return self._create_client(access_token)
        
        await asyncio.sleep(0.1)
    
    raise ConnectionPoolExhausted("No connections available")
```

## Testing Strategy

### Unit Tests

1. **Cache Manager Tests**
   - Test TTL expiration
   - Test pattern-based invalidation
   - Test cache hit/miss behavior

2. **Connection Pool Tests**
   - Test client reuse
   - Test pool size limits
   - Test concurrent access

3. **Query Optimization Tests**
   - Verify batch queries use IN clauses
   - Verify field selection in queries
   - Count queries executed per operation

### Property-Based Tests

1. **Query Count Property** (Property 1)
   - Generate random numbers of exercises (1-100)
   - Verify query count remains constant
   - Test with fast-check or Hypothesis

2. **Nesting Depth Property** (Property 2)
   - Generate random API responses
   - Verify max depth ≤ 2
   - Test all endpoints

3. **Field Selection Property** (Property 3)
   - For each list endpoint
   - Verify only specified fields present
   - Test with various field selections

4. **Cache Invalidation Property** (Property 4)
   - For each modification operation
   - Verify cache is cleared
   - Test with random cache states

5. **No SELECT * Property** (Property 5)
   - Intercept all queries
   - Verify no queries use SELECT *
   - Test across all repositories

6. **Logging Properties** (Properties 6, 7)
   - For random requests
   - Verify timing in logs
   - Verify error responses include timing

### Performance Tests

1. **Response Time Benchmarks**
   - Login: < 500ms
   - Get exercises: < 200ms
   - Get templates: < 300ms
   - Get session history: < 400ms
   - Get session detail: < 500ms

2. **Load Tests**
   - 10 concurrent users
   - 100 requests/second
   - Verify no degradation

### Integration Tests

1. **End-to-End Performance**
   - Test complete user flows
   - Measure total time
   - Verify < 2s for complex operations

2. **Cache Integration**
   - Test cache hit rates
   - Verify invalidation works
   - Test cache failures don't break app

## Implementation Notes

### Priority Order

**Phase 1: Quick Wins (Target: 1-2 hours)** ✅ COMPLETED
1. Add missing database indexes
2. Remove email confirmation check from login (cache it)
3. Reduce API timeout to 10s
4. Add performance logging middleware

**Phase 2: Query Optimization (Target: 2-3 hours)** ✅ COMPLETED
5. Optimize `get_last_template_workout()` to use batch query
6. Add field selection to list endpoints
7. Optimize session queries with nested selects
8. Add query counting in tests

**Phase 3: Caching (Target: 2-3 hours)** ✅ COMPLETED
9. Implement simple cache manager
10. Cache exercise and template lists
11. Add cache invalidation on modifications
12. Test cache behavior

**Phase 4: Connection Pooling (Target: 1-2 hours)** ✅ COMPLETED
13. Implement connection pool
14. Update services to use pooled clients
15. Test concurrent access
16. Monitor connection usage

**Phase 5: Client Creation Optimization (Target: 2-3 hours)** 🚨 NEW - CRITICAL
17. Pre-warm connection pool on startup
18. Implement service singletons with dependency injection
19. Update FastAPI to use pre-initialized services
20. Eliminate synchronous client creation in request handlers

### Supabase Query Optimization Examples

**Before (N+1 pattern):**
```python
# Gets template
template = client.table("workout_templates").select("*").eq("id", template_id).single()

# Then loops through exercises
for exercise_id in exercise_ids:
    exercise = client.table("exercises").select("*").eq("id", exercise_id).single()
```

**After (single query with join):**
```python
template = client.table("workout_templates").select(
    "*, template_exercises(order_index, exercises(id, name))"
).eq("id", template_id).single()
```

**Before (multiple queries):**
```python
sessions = client.table("workout_sessions").select("*").eq("user_id", user_id)
for session in sessions:
    exercises = client.table("session_exercises").select("*").eq("session_id", session["id"])
```

**After (nested select):**
```python
sessions = client.table("workout_sessions").select(
    "id, started_at, completed_at, status, template_id, "
    "session_exercises(id, order_index, exercises(id, name))"
).eq("user_id", user_id)
```

### Field Selection Examples

**Before (over-fetching):**
```python
# Returns all fields including timestamps, metadata, etc.
exercises = client.table("exercises").select("*").eq("user_id", user_id)
```

**After (minimal fields):**
```python
# Returns only what's needed for list view
exercises = client.table("exercises").select("id, name").eq("user_id", user_id)
```

### Cache Key Generation

```python
def generate_cache_key(entity: str, user_id: UUID, identifier: Optional[str] = None) -> str:
    """Generate consistent cache key."""
    if identifier:
        return f"{entity}:{user_id}:{identifier}"
    return f"{entity}:{user_id}:all"

def invalidate_entity_cache(entity: str, user_id: UUID) -> None:
    """Invalidate all cache entries for an entity."""
    pattern = f"{entity}:{user_id}:*"
    cache.invalidate(pattern)
```

## Performance Monitoring

### Metrics to Track

1. **Response Times**
   - P50, P95, P99 latencies
   - Per-endpoint breakdown
   - Trend over time

2. **Query Performance**
   - Query count per request
   - Slow query log (>100ms)
   - Index usage statistics

3. **Cache Performance**
   - Hit rate
   - Miss rate
   - Eviction rate
   - Memory usage

4. **Connection Pool**
   - Active connections
   - Pool utilization
   - Wait times

### Logging Format

```python
{
    "timestamp": "2024-01-15T10:30:00Z",
    "level": "INFO",
    "endpoint": "/api/exercises",
    "method": "GET",
    "user_id": "uuid",
    "duration_ms": 245,
    "query_count": 1,
    "cache_hit": true,
    "status_code": 200
}
```

## New Optimization Components

### 5. Connection Pool Pre-warming

**Purpose:** Eliminate first-request latency by pre-creating clients

```python
class PreWarmedConnectionPool(ConnectionPool):
    """Connection pool with pre-warming capabilities."""
    
    async def initialize(self, min_connections: int = 3):
        """Pre-warm the pool with minimum connections."""
        for _ in range(min_connections):
            client = self._create_client()
            await self.return_client(client)
    
    async def maintain_minimum_size(self):
        """Background task to maintain minimum pool size."""
        while True:
            stats = await self.get_pool_stats()
            if stats['available'] < 2:  # Minimum 2 connections
                client = self._create_client()
                await self.return_client(client)
            await asyncio.sleep(30)  # Check every 30 seconds
```

### 6. Service Dependency Injection

**Purpose:** Pre-initialize services with pooled clients

```python
class ServiceContainer:
    """Dependency injection container for services."""
    
    def __init__(self):
        self._services = {}
        self._pool = None
    
    async def initialize(self):
        """Initialize all services with pooled clients."""
        self._pool = get_connection_pool()
        await self._pool.initialize()  # Pre-warm
        
        # Pre-initialize services
        self._services['exercise'] = ExerciseService(
            client=await self._pool.get_client()
        )
        self._services['template'] = TemplateService(
            client=await self._pool.get_client()
        )
        # ... other services
    
    def get_service(self, service_name: str):
        """Get pre-initialized service instance."""
        return self._services[service_name]
```

### 7. FastAPI Startup Optimization

**Purpose:** Initialize services during app startup, not per request

```python
# In main.py
@app.on_event("startup")
async def startup_event():
    """Initialize services and pre-warm connections."""
    global service_container
    service_container = ServiceContainer()
    await service_container.initialize()
    
    # Start background tasks
    asyncio.create_task(maintain_connection_pool())

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up connections."""
    pool = get_connection_pool()
    await pool.close_all()
```

### Performance Targets After New Optimizations

- **Service initialization: <10ms** (reuse existing instances)
- **First request to endpoint: <200ms** (pre-warmed connections)
- **Subsequent requests: <100ms** (cached + pooled)
- **Database operations: <50ms** (optimized queries + indexes)

## Rollback Plan

If performance optimizations cause issues:

1. **Disable pre-warming** - Set min_connections to 0
2. **Disable service singletons** - Revert to per-request service creation
3. **Disable caching** - Set TTL to 0
4. **Revert to old queries** - Keep old methods as fallback
5. **Disable connection pooling** - Use direct client creation
6. **Remove new indexes** - If they cause write performance issues

Each optimization should be feature-flagged for easy rollback.
