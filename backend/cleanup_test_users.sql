-- ============================================
-- Cleanup Script: Delete All Test Users
-- ============================================
-- Run this in Supabase SQL Editor to delete all users and their data
-- WARNING: This will delete ALL users and ALL data!
-- Use with caution!

-- Step 1: Delete all user-related data (in correct order due to foreign keys)
DELETE FROM email_confirmations;
DELETE FROM exercise_sets;
DELETE FROM session_exercises;
DELETE FROM workout_sessions;
DELETE FROM template_exercises;
DELETE FROM workout_templates;
DELETE FROM exercises;

-- Step 2: Delete all users from auth
DELETE FROM auth.users;

-- Step 3: Verify cleanup
SELECT 
  'auth.users' as table_name, 
  COUNT(*) as remaining_records 
FROM auth.users
UNION ALL
SELECT 'email_confirmations', COUNT(*) FROM email_confirmations
UNION ALL
SELECT 'exercises', COUNT(*) FROM exercises
UNION ALL
SELECT 'workout_templates', COUNT(*) FROM workout_templates
UNION ALL
SELECT 'template_exercises', COUNT(*) FROM template_exercises
UNION ALL
SELECT 'workout_sessions', COUNT(*) FROM workout_sessions
UNION ALL
SELECT 'session_exercises', COUNT(*) FROM session_exercises
UNION ALL
SELECT 'exercise_sets', COUNT(*) FROM exercise_sets
ORDER BY table_name;

-- Expected result: All counts should be 0
