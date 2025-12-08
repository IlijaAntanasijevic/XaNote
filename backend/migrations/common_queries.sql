-- Common Database Queries for Gym Tracker
-- Use these queries in Supabase SQL Editor for testing and debugging

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Check all tables exist
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
ORDER BY table_name;

-- Check all indexes
SELECT 
    tablename, 
    indexname,
    indexdef
FROM pg_indexes 
WHERE schemaname = 'public' 
ORDER BY tablename, indexname;

-- Check RLS is enabled on all tables
SELECT 
    schemaname,
    tablename,
    rowsecurity
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY tablename;

-- Check all RLS policies
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd,
    qual,
    with_check
FROM pg_policies 
WHERE schemaname = 'public'
ORDER BY tablename, policyname;

-- ============================================================================
-- USER AND AUTHENTICATION QUERIES
-- ============================================================================

-- List all users
SELECT 
    id, 
    email, 
    created_at,
    last_sign_in_at
FROM auth.users 
ORDER BY created_at DESC;

-- Count users
SELECT COUNT(*) as total_users 
FROM auth.users;

-- ============================================================================
-- DATA OVERVIEW QUERIES
-- ============================================================================

-- Count records in each table
SELECT 'exercises' as table_name, COUNT(*) as count FROM exercises
UNION ALL
SELECT 'workout_templates', COUNT(*) FROM workout_templates
UNION ALL
SELECT 'template_exercises', COUNT(*) FROM template_exercises
UNION ALL
SELECT 'workout_sessions', COUNT(*) FROM workout_sessions
UNION ALL
SELECT 'session_exercises', COUNT(*) FROM session_exercises
UNION ALL
SELECT 'exercise_sets', COUNT(*) FROM exercise_sets;

-- ============================================================================
-- EXERCISES QUERIES
-- ============================================================================

-- List all exercises with user info
SELECT 
    e.id,
    e.name,
    e.user_id,
    u.email as user_email,
    e.created_at
FROM exercises e
JOIN auth.users u ON u.id = e.user_id
ORDER BY e.name;

-- Count exercises per user
SELECT 
    u.email,
    COUNT(e.id) as exercise_count
FROM auth.users u
LEFT JOIN exercises e ON e.user_id = u.id
GROUP BY u.id, u.email
ORDER BY exercise_count DESC;

-- ============================================================================
-- WORKOUT TEMPLATES QUERIES
-- ============================================================================

-- List all templates with exercise count
SELECT 
    wt.id,
    wt.name,
    wt.training_day,
    u.email as user_email,
    COUNT(te.id) as exercise_count,
    wt.created_at
FROM workout_templates wt
JOIN auth.users u ON u.id = wt.user_id
LEFT JOIN template_exercises te ON te.template_id = wt.id
GROUP BY wt.id, wt.name, wt.training_day, u.email, wt.created_at
ORDER BY wt.created_at DESC;

-- Show template with all exercises
SELECT 
    wt.name as template_name,
    wt.training_day,
    te.order_index,
    e.name as exercise_name
FROM workout_templates wt
JOIN template_exercises te ON te.template_id = wt.id
JOIN exercises e ON e.id = te.exercise_id
WHERE wt.id = 'template-id-here'
ORDER BY te.order_index;

-- ============================================================================
-- WORKOUT SESSIONS QUERIES
-- ============================================================================

-- List all sessions with details
SELECT 
    ws.id,
    u.email as user_email,
    wt.name as template_name,
    ws.status,
    ws.started_at,
    ws.completed_at,
    EXTRACT(EPOCH FROM (ws.completed_at - ws.started_at))/60 as duration_minutes
FROM workout_sessions ws
JOIN auth.users u ON u.id = ws.user_id
LEFT JOIN workout_templates wt ON wt.id = ws.template_id
ORDER BY ws.started_at DESC;

-- Count sessions by status
SELECT 
    status,
    COUNT(*) as count
FROM workout_sessions
GROUP BY status;

-- Active sessions per user
SELECT 
    u.email,
    COUNT(ws.id) as active_sessions
FROM auth.users u
LEFT JOIN workout_sessions ws ON ws.user_id = u.id AND ws.status = 'active'
GROUP BY u.id, u.email
HAVING COUNT(ws.id) > 0;

-- ============================================================================
-- EXERCISE SETS QUERIES
-- ============================================================================

-- Show all sets for a specific session
SELECT 
    e.name as exercise_name,
    se.order_index as exercise_order,
    es.set_number,
    es.weight,
    es.reps,
    es.created_at
FROM workout_sessions ws
JOIN session_exercises se ON se.session_id = ws.id
JOIN exercises e ON e.id = se.exercise_id
JOIN exercise_sets es ON es.session_exercise_id = se.id
WHERE ws.id = 'session-id-here'
ORDER BY se.order_index, es.set_number;

-- Total volume (weight × reps) per session
SELECT 
    ws.id,
    ws.started_at,
    SUM(es.weight * es.reps) as total_volume
FROM workout_sessions ws
JOIN session_exercises se ON se.session_id = ws.id
JOIN exercise_sets es ON es.session_exercise_id = se.id
WHERE ws.status = 'completed'
GROUP BY ws.id, ws.started_at
ORDER BY ws.started_at DESC;

-- ============================================================================
-- PROGRESSION TRACKING QUERIES
-- ============================================================================

-- Exercises marked for progression
SELECT 
    u.email,
    e.name as exercise_name,
    ws.started_at as session_date,
    se.needs_progression
FROM session_exercises se
JOIN workout_sessions ws ON ws.id = se.session_id
JOIN exercises e ON e.id = se.exercise_id
JOIN auth.users u ON u.id = ws.user_id
WHERE se.needs_progression = true
ORDER BY ws.started_at DESC;

-- Exercise progression history (weight over time)
SELECT 
    ws.started_at::date as workout_date,
    e.name as exercise_name,
    es.set_number,
    es.weight,
    es.reps
FROM workout_sessions ws
JOIN session_exercises se ON se.session_id = ws.id
JOIN exercises e ON e.id = se.exercise_id
JOIN exercise_sets es ON es.session_exercise_id = se.id
WHERE e.id = 'exercise-id-here'
  AND ws.status = 'completed'
ORDER BY ws.started_at, es.set_number;

-- Max weight per exercise
SELECT 
    e.name as exercise_name,
    MAX(es.weight) as max_weight,
    MAX(es.reps) as max_reps_at_any_weight
FROM exercises e
JOIN session_exercises se ON se.exercise_id = e.id
JOIN exercise_sets es ON es.session_exercise_id = se.id
JOIN workout_sessions ws ON ws.id = se.session_id
WHERE ws.status = 'completed'
GROUP BY e.id, e.name
ORDER BY e.name;

-- ============================================================================
-- CLEANUP QUERIES (USE WITH CAUTION!)
-- ============================================================================

-- Delete all data for a specific user (cascade will handle related records)
-- DELETE FROM exercises WHERE user_id = 'user-id-here';
-- DELETE FROM workout_templates WHERE user_id = 'user-id-here';
-- DELETE FROM workout_sessions WHERE user_id = 'user-id-here';

-- Delete all test data (DANGEROUS - removes all data!)
-- TRUNCATE TABLE exercise_sets CASCADE;
-- TRUNCATE TABLE session_exercises CASCADE;
-- TRUNCATE TABLE workout_sessions CASCADE;
-- TRUNCATE TABLE template_exercises CASCADE;
-- TRUNCATE TABLE workout_templates CASCADE;
-- TRUNCATE TABLE exercises CASCADE;

-- ============================================================================
-- TESTING QUERIES
-- ============================================================================

-- Insert test exercise (replace user_id with actual user UUID)
-- INSERT INTO exercises (user_id, name) 
-- VALUES ('user-uuid-here', 'Test Exercise');

-- Insert test template
-- INSERT INTO workout_templates (user_id, name, training_day)
-- VALUES ('user-uuid-here', 'Test Template', 'Push Day');

-- Check constraints are working
-- This should fail (negative weight):
-- INSERT INTO exercise_sets (session_exercise_id, set_number, weight, reps)
-- VALUES ('some-uuid', 1, -10, 10);

-- This should fail (zero reps):
-- INSERT INTO exercise_sets (session_exercise_id, set_number, weight, reps)
-- VALUES ('some-uuid', 1, 100, 0);

-- ============================================================================
-- PERFORMANCE QUERIES
-- ============================================================================

-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Check index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;

-- Check slow queries (if pg_stat_statements is enabled)
-- SELECT query, calls, total_time, mean_time
-- FROM pg_stat_statements
-- ORDER BY mean_time DESC
-- LIMIT 10;
