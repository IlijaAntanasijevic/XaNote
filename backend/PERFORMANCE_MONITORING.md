# Performance Monitoring Guide

## Overview

This guide explains how to monitor API performance, identify bottlenecks, and troubleshoot issues in the gym tracker application.

## Checking Response Times

### 1. Browser DevTools

**Chrome/Firefox DevTools:**

1. Open DevTools (F12)
2. Go to Network tab
3. Make API requests
4. Look at the "Time" column for total request time
5. Check Response Headers for `X-Response-Time` (server-side processing)

**What to look for:**
- Total time = Network latency + Server processing + Client processing
- `X-Response-Time` = Server processing only
- If total time >> X-Response-Time, issue is network/client-side
- If X-Response-Time is high, issue is server-side

### 2. Server Logs

The performance middleware logs all requests with timing:

```
INFO: GET /api/exercises 200 OK 145ms
INFO: GET /api/templates 200 OK 89ms
INFO: POST /api/sessions 201 Created 234ms
```

**Slow request warnings (> 500ms):**
```
WARNING: Slow request: /api/sessions/123 took 0.78s
```

### 3. Programmatic Monitoring

Add response time tracking to your frontend:

```javascript
// In api.js or a monitoring utility
const monitorPerformance = async (url, fetchFn) => {
  const start = performance.now();
  const response = await fetchFn();
  const clientTime = performance.now() - start;
  const serverTime = parseFloat(response.headers.get('X-Response-Time') || '0');
  
  console.log({
    url,
    clientTime: `${clientTime.toFixed(0)}ms`,
    serverTime: response.headers.get('X-Response-Time'),
    networkTime: `${(clientTime - serverTime * 1000).toFixed(0)}ms`
  });
  
  return response;
};
```

### 4. Performance Measurement Script

Use the included `measure_performance.py` script:

```bash
cd backend
python measure_performance.py
```

**Output:**
```
Testing API Performance...
================================

Login: 245ms ✓ (target: <500ms)
Get Exercises: 89ms ✓ (target: <200ms)
Get Templates: 134ms ✓ (target: <300ms)
Get Session History: 312ms ✓ (target: <400ms)
Get Session Detail: 423ms ✓ (target: <500ms)

All targets met! ✓
```

## Monitoring Cache Hit Rates

### 1. Cache Logging

The cache manager logs cache operations:

```python
# In cache_manager.py, add logging:
import logging
logger = logging.getLogger(__name__)

def get(self, key: str) -> Optional[Any]:
    if key in self._cache:
        value, expiry = self._cache[key]
        if time.time() < expiry:
            logger.debug(f"Cache HIT: {key}")
            return value
        else:
            logger.debug(f"Cache EXPIRED: {key}")
            del self._cache[key]
    else:
        logger.debug(f"Cache MISS: {key}")
    return None
```

### 2. Cache Statistics

Add cache statistics endpoint (optional):

```python
# In cache_manager.py
class CacheManager:
    def __init__(self):
        self._cache: Dict[str, Tuple[Any, float]] = {}
        self._default_ttl = 300
        self._hits = 0
        self._misses = 0
    
    def get_stats(self) -> Dict[str, Any]:
        total = self._hits + self._misses
        hit_rate = (self._hits / total * 100) if total > 0 else 0
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": f"{hit_rate:.1f}%",
            "cache_size": len(self._cache),
            "memory_items": len(self._cache)
        }
```

### 3. Monitor Cache Effectiveness

**Good cache performance:**
- Hit rate > 70% for list endpoints
- Response time < 10ms for cache hits
- Cache size stable (not growing indefinitely)

**Poor cache performance:**
- Hit rate < 30%
- Frequent invalidations
- Cache size growing rapidly

**Check cache stats:**
```bash
# Add to your monitoring script
curl http://localhost:8000/api/cache/stats
```

## Identifying Slow Queries

### 1. Server Logs

Slow queries are automatically logged:

```
WARNING: Slow request: GET /api/sessions/123 took 0.78s
```

### 2. Database Query Logging

Enable Supabase query logging in development:

```python
# In database.py or connection_pool.py
import os

if os.getenv("ENVIRONMENT") == "development":
    # Log all queries
    logger.setLevel(logging.DEBUG)
```

### 3. Query Analysis

For slow queries, check:

1. **Are indexes being used?**
   - Run `EXPLAIN ANALYZE` on slow queries
   - Verify indexes exist: `\d+ table_name` in psql

2. **Is the query doing a table scan?**
   - Look for "Seq Scan" in EXPLAIN output
   - Should see "Index Scan" for optimized queries

3. **Is the query fetching too much data?**
   - Check if SELECT * is being used
   - Verify field selection is applied

4. **Are there N+1 patterns?**
   - Count queries per request
   - Should be 1-3 queries max for most endpoints

### 4. Query Counting

Add query counting to tests:

```python
# In tests
class QueryCounter:
    def __init__(self):
        self.count = 0
    
    def increment(self):
        self.count += 1
    
    def reset(self):
        self.count = 0

# Mock Supabase client to count queries
def test_query_count():
    counter = QueryCounter()
    # ... test that verifies query count is reasonable
```

## Performance Metrics Dashboard

### Key Metrics to Track

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| P50 Response Time | < 200ms | > 500ms |
| P95 Response Time | < 500ms | > 1000ms |
| P99 Response Time | < 1000ms | > 2000ms |
| Cache Hit Rate | > 70% | < 50% |
| Slow Queries (>500ms) | < 1% | > 5% |
| Active Connections | < 8/10 | 10/10 (exhausted) |
| Error Rate | < 0.1% | > 1% |

### Setting Up Monitoring

#### Option 1: Simple Log Monitoring

```bash
# Monitor slow requests in real-time
tail -f logs/app.log | grep "Slow request"

# Count slow requests
grep "Slow request" logs/app.log | wc -l

# Find slowest endpoints
grep "Slow request" logs/app.log | sort -t: -k3 -n | tail -10
```

#### Option 2: Structured Logging

Update logging configuration to output JSON:

```python
# In main.py
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        if hasattr(record, 'endpoint'):
            log_data['endpoint'] = record.endpoint
        if hasattr(record, 'duration_ms'):
            log_data['duration_ms'] = record.duration_ms
        return json.dumps(log_data)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.getLogger().addHandler(handler)
```

#### Option 3: Application Performance Monitoring (APM)

For production, consider using APM tools:

- **Sentry** - Error tracking + performance monitoring
- **New Relic** - Full APM suite
- **DataDog** - Infrastructure + APM
- **Prometheus + Grafana** - Open source monitoring

### Custom Monitoring Endpoint

Add a health/metrics endpoint:

```python
# In main.py or new routes/monitoring.py
from fastapi import APIRouter
from app.cache.cache_manager import cache_manager
from app.database.connection_pool import connection_pool

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "cache": cache_manager.get_stats(),
        "connections": {
            "active": connection_pool.active_count(),
            "max": connection_pool.max_connections,
            "utilization": f"{connection_pool.active_count() / connection_pool.max_connections * 100:.1f}%"
        }
    }
```

## Troubleshooting Guide

### Problem: High Response Times (> 1s)

**Diagnosis:**
1. Check `X-Response-Time` header
2. Look for slow query logs
3. Check cache hit rate
4. Verify indexes are applied

**Solutions:**
- If server time is high: Optimize queries, check indexes
- If network time is high: Check network latency, CDN issues
- If cache hit rate is low: Increase TTL, check invalidation logic
- If indexes missing: Run migration 005_performance_indexes.sql

### Problem: Cache Not Working

**Diagnosis:**
1. Check cache logs for hits/misses
2. Verify TTL is not 0
3. Check if invalidation is too aggressive

**Solutions:**
- Enable cache debug logging
- Verify cache_manager is initialized
- Check memory usage (cache is in-memory)
- Verify cache keys are consistent

### Problem: Connection Pool Exhausted

**Diagnosis:**
1. Check active connection count
2. Look for "No connections available" errors
3. Check if connections are being returned

**Solutions:**
- Increase max pool size (default: 10)
- Check for connection leaks (connections not returned)
- Verify services are using pooled clients correctly
- Add connection timeout handling

### Problem: Slow Queries Despite Indexes

**Diagnosis:**
1. Run EXPLAIN ANALYZE on slow query
2. Check if indexes are being used
3. Verify query is using correct fields

**Solutions:**
- Ensure WHERE clause uses indexed columns
- Check if RLS policies are causing issues
- Verify statistics are up to date: `ANALYZE table_name`
- Consider adding covering indexes

### Problem: Memory Usage Growing

**Diagnosis:**
1. Check cache size
2. Monitor memory over time
3. Check for memory leaks

**Solutions:**
- Reduce cache TTL
- Add cache size limits
- Implement LRU eviction
- Check for circular references in cached objects

### Problem: Inconsistent Performance

**Diagnosis:**
1. Check if issue is time-based (cache expiry?)
2. Monitor during peak vs off-peak
3. Check database connection count

**Solutions:**
- Warm up cache on startup
- Increase cache TTL for stable data
- Add connection pool pre-warming
- Check for database connection limits

## Performance Testing

### Load Testing

Use tools like Apache Bench or k6:

```bash
# Apache Bench - 100 requests, 10 concurrent
ab -n 100 -c 10 http://localhost:8000/api/exercises

# k6 - More advanced load testing
k6 run load_test.js
```

### Continuous Performance Testing

Add performance tests to CI/CD:

```python
# In tests/test_performance.py
import pytest
import time

def test_exercise_list_performance():
    start = time.time()
    response = client.get("/api/exercises")
    duration = time.time() - start
    
    assert response.status_code == 200
    assert duration < 0.2, f"Exercise list took {duration}s (target: <200ms)"
```

### Regression Testing

Track performance over time:

```bash
# Run before and after changes
python measure_performance.py > performance_before.txt
# Make changes
python measure_performance.py > performance_after.txt
diff performance_before.txt performance_after.txt
```

## Best Practices

1. **Monitor in Production**: Set up alerts for slow requests
2. **Track Trends**: Monitor performance over time, not just point-in-time
3. **Test with Real Data**: Use production-like data volumes in staging
4. **Profile Regularly**: Run performance tests weekly
5. **Set Baselines**: Establish performance baselines for each endpoint
6. **Alert on Degradation**: Alert when performance degrades > 20%
7. **Review Logs**: Regularly review slow query logs
8. **Optimize Iteratively**: Focus on slowest endpoints first

## Resources

- `measure_performance.py` - Performance measurement script
- `API_PERFORMANCE_DOCUMENTATION.md` - API optimization details
- `DEPLOYMENT_CHECKLIST.md` - Deployment guide
- Server logs - Real-time performance data
- Browser DevTools - Client-side performance analysis
