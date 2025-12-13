# Performance Optimization Deployment Checklist

## Pre-Deployment

### 1. Review Changes

- [ ] Review all code changes in this optimization effort
- [ ] Verify all tests pass locally
- [ ] Review performance test results
- [ ] Confirm performance targets are met

### 2. Backup Current State

- [ ] Backup production database
- [ ] Document current performance metrics (baseline)
- [ ] Save current configuration files
- [ ] Tag current production code version

### 3. Prepare Rollback Plan

- [ ] Document rollback steps
- [ ] Prepare rollback scripts
- [ ] Test rollback procedure in staging
- [ ] Identify rollback decision criteria

## Database Migration

### 1. Run Performance Indexes Migration

**File:** `backend/migrations/005_performance_indexes.sql`

**Steps:**

```bash
# 1. Connect to database
psql -h <host> -U <user> -d <database>

# 2. Run migration
\i backend/migrations/005_performance_indexes.sql

# 3. Verify indexes were created
\d+ email_confirmations
\d+ workout_sessions
\d+ session_exercises
\d+ exercise_sets

# 4. Check for index creation errors
SELECT * FROM pg_stat_user_indexes WHERE schemaname = 'public';
```

**Expected Indexes:**
- `idx_email_confirmations_user_confirmed` on `email_confirmations(user_id, confirmed)`
- `idx_workout_sessions_user_started_status` on `workout_sessions(user_id, started_at DESC, status)`
- `idx_session_exercises_session_exercise` on `session_exercises(session_id, exercise_id)`
- `idx_exercise_sets_session_exercise_covering` on `exercise_sets(session_exercise_id, set_number, weight, reps)`

**Verification:**

```sql
-- Check index usage (run after some production traffic)
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;
```

### 2. Verify Migration Success

- [ ] All indexes created successfully
- [ ] No errors in migration log
- [ ] Indexes are being used (check EXPLAIN plans)
- [ ] No performance degradation on writes

## Configuration Verification

### 1. Cache Configuration

**File:** `backend/app/cache/cache_manager.py`

**Verify:**
- [ ] Default TTL is set to 300 seconds (5 minutes)
- [ ] Cache is enabled (TTL > 0)
- [ ] Cache invalidation patterns are correct

**Configuration:**
```python
class CacheManager:
    def __init__(self):
        self._cache: Dict[str, Tuple[Any, float]] = {}
        self._default_ttl = 300  # ✓ 5 minutes
```

**Test Cache:**
```bash
# Make request twice, second should be faster
curl -w "@curl-format.txt" http://localhost:8000/api/exercises
curl -w "@curl-format.txt" http://localhost:8000/api/exercises
```

### 2. Connection Pool Settings

**File:** `backend/app/database/connection_pool.py`

**Verify:**
- [ ] Max connections set to 10
- [ ] Pool is initialized on startup
- [ ] Thread safety is enabled

**Configuration:**
```python
class ConnectionPool:
    def __init__(self, max_connections: int = 10):  # ✓ Max 10
        self._pool: List[Client] = []
        self._max_connections = max_connections
        self._lock = asyncio.Lock()  # ✓ Thread-safe
```

**Test Pool:**
```bash
# Check pool initialization in logs
grep "Connection pool initialized" logs/app.log

# Monitor active connections
curl http://localhost:8000/health
```

### 3. Performance Middleware

**File:** `backend/app/middleware/performance.py`

**Verify:**
- [ ] Middleware is registered in main.py
- [ ] X-Response-Time header is added
- [ ] Slow requests (>500ms) are logged

**Configuration:**
```python
# In main.py
from app.middleware.performance import PerformanceMiddleware
app.add_middleware(PerformanceMiddleware)  # ✓ Registered
```

**Test Middleware:**
```bash
# Check for X-Response-Time header
curl -I http://localhost:8000/api/exercises

# Should see:
# X-Response-Time: 0.145s
```

### 4. API Timeout

**File:** `frontend/src/lib/api.js`

**Verify:**
- [ ] Timeout reduced from 30000ms to 10000ms
- [ ] Timeout errors are handled gracefully

**Configuration:**
```javascript
const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 10000,  // ✓ 10 seconds
});
```

## Staging Environment Testing

### 1. Deploy to Staging

- [ ] Deploy backend changes to staging
- [ ] Deploy frontend changes to staging
- [ ] Run database migration on staging
- [ ] Verify staging environment is healthy

### 2. Run Performance Tests

**Use the performance measurement script:**

```bash
cd backend
python measure_performance.py
```

**Expected Results:**
- [ ] Login: < 500ms
- [ ] Get exercises: < 200ms
- [ ] Get templates: < 300ms
- [ ] Get session history: < 400ms
- [ ] Get session detail: < 500ms

### 3. Functional Testing

Test all major user flows:

- [ ] User registration and login
- [ ] Create/edit/delete exercises
- [ ] Create/edit/delete templates
- [ ] Start workout session
- [ ] Log sets during workout
- [ ] Complete workout
- [ ] View workout history
- [ ] View exercise progress

### 4. Load Testing

Run load tests to verify performance under load:

```bash
# Apache Bench - 100 requests, 10 concurrent
ab -n 100 -c 10 -H "Authorization: Bearer <token>" \
   http://staging.example.com/api/exercises

# Expected: All requests < 500ms
```

### 5. Cache Testing

- [ ] Verify cache hits in logs
- [ ] Test cache invalidation (modify data, verify cache cleared)
- [ ] Verify cache expiry (wait 5 minutes, verify refetch)
- [ ] Test cache failure handling (disable cache, verify fallback)

### 6. Connection Pool Testing

- [ ] Monitor active connections under load
- [ ] Verify connections are reused
- [ ] Test pool exhaustion handling (simulate high load)
- [ ] Verify no connection leaks

### 7. Monitor Staging

Monitor staging for 24-48 hours:

- [ ] Check error rates
- [ ] Monitor response times
- [ ] Review slow query logs
- [ ] Check cache hit rates
- [ ] Monitor memory usage
- [ ] Verify no connection pool issues

## Production Deployment

### 1. Pre-Deployment Checklist

- [ ] All staging tests passed
- [ ] Performance targets met in staging
- [ ] Rollback plan is ready
- [ ] Team is available for monitoring
- [ ] Deployment window scheduled (low traffic time)

### 2. Deploy Backend

```bash
# 1. Pull latest code
git pull origin main

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run database migration
psql -h <prod-host> -U <user> -d <database> -f backend/migrations/005_performance_indexes.sql

# 4. Restart backend service
systemctl restart gym-tracker-backend
# OR
docker-compose restart backend
# OR (Railway/Heroku)
git push production main
```

### 3. Deploy Frontend

```bash
# 1. Pull latest code
git pull origin main

# 2. Install dependencies
npm install

# 3. Build production bundle
npm run build

# 4. Deploy to hosting (Netlify/Vercel)
netlify deploy --prod
# OR
vercel --prod
```

### 4. Verify Deployment

- [ ] Backend is running (check health endpoint)
- [ ] Frontend is accessible
- [ ] Database migration applied successfully
- [ ] No errors in logs
- [ ] All services are healthy

### 5. Smoke Tests

Run quick smoke tests in production:

- [ ] Login works
- [ ] Can fetch exercises
- [ ] Can fetch templates
- [ ] Can view workout history
- [ ] X-Response-Time header is present

## Post-Deployment Monitoring

### First Hour

Monitor closely for the first hour:

- [ ] Check error rates (should be < 0.1%)
- [ ] Monitor response times (should meet targets)
- [ ] Review logs for errors
- [ ] Check cache hit rates
- [ ] Monitor connection pool usage
- [ ] Verify no slow query warnings

**Commands:**
```bash
# Monitor logs in real-time
tail -f logs/app.log

# Check for errors
grep "ERROR" logs/app.log | tail -20

# Check for slow requests
grep "Slow request" logs/app.log | tail -20

# Monitor response times
grep "GET /api" logs/app.log | tail -50
```

### First 24 Hours

Continue monitoring:

- [ ] Response time trends (should be stable or improving)
- [ ] Error rate trends (should be low and stable)
- [ ] Cache performance (hit rate > 70%)
- [ ] Database performance (query times)
- [ ] Memory usage (should be stable)
- [ ] Connection pool (no exhaustion)

### First Week

- [ ] Review performance metrics daily
- [ ] Compare to pre-deployment baseline
- [ ] Gather user feedback
- [ ] Monitor for any degradation
- [ ] Review slow query logs
- [ ] Optimize further if needed

## Performance Metrics Tracking

### Baseline Metrics (Before Deployment)

Document current performance:

```
Login: _____ ms
Get Exercises: _____ ms
Get Templates: _____ ms
Get Session History: _____ ms
Get Session Detail: _____ ms
Error Rate: _____ %
```

### Post-Deployment Metrics

Track improvements:

```
Login: _____ ms (___% improvement)
Get Exercises: _____ ms (___% improvement)
Get Templates: _____ ms (___% improvement)
Get Session History: _____ ms (___% improvement)
Get Session Detail: _____ ms (___% improvement)
Error Rate: _____ % (___% change)
```

## Rollback Procedure

### When to Rollback

Rollback if:
- Error rate increases > 5%
- Response times degrade > 50%
- Critical functionality breaks
- Database issues occur
- Connection pool exhaustion

### Rollback Steps

1. **Revert Code:**
```bash
# Backend
git revert <commit-hash>
git push production main

# Frontend
git revert <commit-hash>
netlify deploy --prod
```

2. **Rollback Database (if needed):**
```sql
-- Drop new indexes if causing issues
DROP INDEX IF EXISTS idx_email_confirmations_user_confirmed;
DROP INDEX IF EXISTS idx_workout_sessions_user_started_status;
DROP INDEX IF EXISTS idx_session_exercises_session_exercise;
DROP INDEX IF EXISTS idx_exercise_sets_session_exercise_covering;
```

3. **Verify Rollback:**
- [ ] Application is functional
- [ ] Error rates return to normal
- [ ] Response times are acceptable
- [ ] No data loss occurred

4. **Post-Rollback:**
- [ ] Document what went wrong
- [ ] Fix issues in staging
- [ ] Re-test before next deployment attempt

## Success Criteria

Deployment is successful if:

- [ ] All performance targets met
- [ ] Error rate < 0.1%
- [ ] No critical bugs reported
- [ ] Cache hit rate > 70%
- [ ] No connection pool issues
- [ ] User feedback is positive
- [ ] Response times improved vs baseline

## Documentation Updates

After successful deployment:

- [ ] Update README with new performance metrics
- [ ] Document any configuration changes
- [ ] Update API documentation if needed
- [ ] Share performance improvements with team
- [ ] Update monitoring dashboards

## Support and Escalation

### Contact Information

- **On-Call Engineer:** _____________
- **Database Admin:** _____________
- **DevOps Lead:** _____________

### Escalation Path

1. Check logs and metrics
2. Attempt quick fixes (restart services, clear cache)
3. Contact on-call engineer if issues persist
4. Escalate to database admin for DB issues
5. Initiate rollback if critical issues

## Additional Resources

- `API_PERFORMANCE_DOCUMENTATION.md` - API optimization details
- `PERFORMANCE_MONITORING.md` - Monitoring guide
- `measure_performance.py` - Performance testing script
- `backend/migrations/005_performance_indexes.sql` - Database migration
- Server logs - Real-time monitoring

## Notes

- Schedule deployment during low-traffic hours
- Have team available for monitoring
- Test rollback procedure before deployment
- Document any issues encountered
- Celebrate successful deployment! 🎉
