# API Performance Optimization Documentation

## Overview

This document describes the performance optimizations implemented in the gym tracker API to reduce response times from 1.8-2.5 seconds to under 500ms for most operations.

## Response Headers

### X-Response-Time

All API responses now include an `X-Response-Time` header that indicates the server-side processing time.

**Format:** `X-Response-Time: 0.245s`

**Usage:**
- Monitor endpoint performance in browser DevTools
- Track performance degradation over time
- Identify slow requests in production

**Example:**
```javascript
fetch('/api/exercises')
  .then(response => {
    const responseTime = response.headers.get('X-Response-Time');
    console.log(`Request took ${responseTime}`);
  });
```

## Field Selection in List Endpoints

List endpoints now return only essential fields to reduce payload size and improve response times.

### GET /api/exercises

**Returns:**
```json
[
  {
    "id": "uuid",
    "name": "Bench Press",
    "user_id": "uuid",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

**Excluded fields:** None (minimal schema)

### GET /api/templates

**Returns:**
```json
[
  {
    "id": "uuid",
    "name": "Push Day",
    "user_id": "uuid",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

**Note:** Full exercise details are NOT included in list view. Use `GET /api/templates/{id}` for complete template data.

### GET /api/sessions/history

**Returns:**
```json
[
  {
    "id": "uuid",
    "started_at": "2024-01-15T10:30:00Z",
    "completed_at": "2024-01-15T11:30:00Z",
    "status": "completed",
    "workout_templates": {
      "name": "Push Day"
    }
  }
]
```

**Note:** Exercise sets are NOT included in history view. Use `GET /api/sessions/{id}` for complete session data.

### GET /api/sessions/{id}

**Returns nested data with field selection:**
```json
{
  "id": "uuid",
  "started_at": "2024-01-15T10:30:00Z",
  "status": "active",
  "session_exercises": [
    {
      "id": "uuid",
      "order_index": 0,
      "exercises": {
        "id": "uuid",
        "name": "Bench Press"
      },
      "exercise_sets": [
        {
          "id": "uuid",
          "set_number": 1,
          "weight": 135,
          "reps": 10,
          "session_exercise_id": "uuid"
        }
      ]
    }
  ]
}
```

**Note:** Nested objects exclude unnecessary metadata (created_at, updated_at, user_id on nested objects).

## Caching Behavior

The API implements in-memory caching for frequently accessed data to reduce database load.

### Cached Endpoints

| Endpoint | Cache Key | TTL | Invalidation |
|----------|-----------|-----|--------------|
| GET /api/exercises | `exercises:{user_id}:all` | 5 minutes | On create/update/delete |
| GET /api/templates | `templates:{user_id}:all` | 5 minutes | On create/update/delete |

### Cache Invalidation

Caches are automatically invalidated when data is modified:

- **Create exercise** → Invalidates `exercises:{user_id}:*`
- **Update exercise** → Invalidates `exercises:{user_id}:*`
- **Delete exercise** → Invalidates `exercises:{user_id}:*`
- **Create template** → Invalidates `templates:{user_id}:*`
- **Update template** → Invalidates `templates:{user_id}:*`
- **Delete template** → Invalidates `templates:{user_id}:*`

### Cache Behavior

- **Cache Hit:** Data returned from memory (< 1ms)
- **Cache Miss:** Data fetched from database and cached
- **Cache Expiry:** After 5 minutes, data is refetched on next request
- **Cache Failure:** If cache fails, request falls back to database (graceful degradation)

### Disabling Cache

To disable caching (for debugging), set TTL to 0 in `cache_manager.py`:

```python
self._default_ttl = 0  # Disable caching
```

## Performance Best Practices

### 1. Use List Endpoints for Browsing

Always use list endpoints when displaying multiple items:

```javascript
// ✅ Good - Uses optimized list endpoint
const exercises = await fetch('/api/exercises');

// ❌ Bad - Fetches full details for each item
const exercises = await Promise.all(
  ids.map(id => fetch(`/api/exercises/${id}`))
);
```

### 2. Request Full Details Only When Needed

Fetch complete data only when viewing details:

```javascript
// List view - use list endpoint
const templates = await fetch('/api/templates');

// Detail view - fetch full template
const template = await fetch(`/api/templates/${id}`);
```

### 3. Leverage Caching

Avoid unnecessary refetches within the 5-minute cache window:

```javascript
// ✅ Good - Fetches once, uses cache for 5 minutes
const exercises = await fetch('/api/exercises');

// ❌ Bad - Refetches on every component mount
useEffect(() => {
  fetch('/api/exercises');
}, []); // This is fine, but avoid multiple fetches in quick succession
```

### 4. Monitor Response Times

Use the `X-Response-Time` header to identify slow requests:

```javascript
const response = await fetch('/api/sessions/123');
const responseTime = parseFloat(response.headers.get('X-Response-Time'));

if (responseTime > 0.5) {
  console.warn(`Slow request: ${responseTime}s`);
}
```

### 5. Handle Timeouts Gracefully

The API timeout is set to 10 seconds. Handle timeout errors:

```javascript
try {
  const response = await fetch('/api/endpoint');
} catch (error) {
  if (error.code === 'ECONNABORTED') {
    // Handle timeout
    showError('Request timed out. Please try again.');
  }
}
```

## Database Indexes

The following indexes have been added to optimize query performance:

### email_confirmations
```sql
CREATE INDEX idx_email_confirmations_user_confirmed 
ON email_confirmations(user_id, confirmed);
```
**Purpose:** Fast lookup of email confirmation status during login

### workout_sessions
```sql
CREATE INDEX idx_workout_sessions_user_started_status 
ON workout_sessions(user_id, started_at DESC, status);
```
**Purpose:** Optimized session history queries with sorting

### session_exercises
```sql
CREATE INDEX idx_session_exercises_session_exercise 
ON session_exercises(session_id, exercise_id);
```
**Purpose:** Fast joins between sessions and exercises

### exercise_sets (Covering Index)
```sql
CREATE INDEX idx_exercise_sets_session_exercise_covering 
ON exercise_sets(session_exercise_id, set_number, weight, reps);
```
**Purpose:** Covering index for set queries (no table scan needed)

## Connection Pooling

The API uses connection pooling to reuse Supabase client connections and reduce overhead.

### Configuration

- **Max Pool Size:** 10 connections
- **Connection Reuse:** Clients are returned to pool after use
- **Thread Safety:** Pool uses asyncio locks for concurrent access

### Monitoring

Connection pool metrics are logged:

```
INFO: Connection pool: 7/10 active connections
```

## Performance Targets

| Operation | Target | Typical |
|-----------|--------|---------|
| Login | < 500ms | 200-300ms |
| Get exercises list | < 200ms | 50-100ms (cached) |
| Get templates list | < 300ms | 100-150ms (cached) |
| Get session history | < 400ms | 200-300ms |
| Get session detail | < 500ms | 300-400ms |

## Query Optimization Techniques

### 1. Batch Queries with IN Clause

**Before (N+1 pattern):**
```python
for session_exercise_id in session_exercise_ids:
    sets = client.table("exercise_sets").select("*").eq("session_exercise_id", session_exercise_id)
```

**After (batch query):**
```python
sets = client.table("exercise_sets").select("*").in_("session_exercise_id", session_exercise_ids)
```

### 2. Nested Selects for Joins

**Before (multiple queries):**
```python
session = client.table("workout_sessions").select("*").eq("id", session_id).single()
exercises = client.table("session_exercises").select("*").eq("session_id", session_id)
```

**After (single query with join):**
```python
session = client.table("workout_sessions").select(
    "*, session_exercises(*, exercises(id, name), exercise_sets(*))"
).eq("id", session_id).single()
```

### 3. Field Selection

**Before (over-fetching):**
```python
exercises = client.table("exercises").select("*")
```

**After (minimal fields):**
```python
exercises = client.table("exercises").select("id, name, user_id, created_at, updated_at")
```

## Troubleshooting

### Slow Requests

If you see slow requests (> 500ms):

1. Check the `X-Response-Time` header
2. Look for slow query logs in server output
3. Verify database indexes are applied
4. Check if cache is working (cache hits should be < 1ms)

### Cache Issues

If cache isn't working:

1. Check cache hit/miss logs
2. Verify TTL is not set to 0
3. Check memory usage (cache is in-memory)
4. Verify invalidation is working after modifications

### Connection Pool Exhaustion

If you see "No connections available" errors:

1. Check active connection count
2. Increase max pool size if needed
3. Verify connections are being returned to pool
4. Check for connection leaks

## Migration Guide

See `DEPLOYMENT_CHECKLIST.md` for step-by-step deployment instructions.
