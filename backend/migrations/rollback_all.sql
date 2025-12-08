-- Gym Tracker Database Schema
-- ROLLBACK: Remove all tables, functions, and policies

-- WARNING: This will delete ALL data in the Gym Tracker database!
-- Only use this for development/testing or when you need to start fresh.

-- ============================================================================
-- STEP 1: Disable RLS and Drop Policies
-- ============================================================================

-- Disable RLS on all tables
ALTER TABLE IF EXISTS exercise_sets DISABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS session_exercises DISABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS workout_sessions DISABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS template_exercises DISABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS workout_templates DISABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS exercises DISABLE ROW LEVEL SECURITY;

-- Drop all policies (if they exist)
DROP POLICY IF EXISTS exercise_sets_select_policy ON exercise_sets;
DROP POLICY IF EXISTS exercise_sets_insert_policy ON exercise_sets;
DROP POLICY IF EXISTS exercise_sets_update_policy ON exercise_sets;
DROP POLICY IF EXISTS exercise_sets_delete_policy ON exercise_sets;

DROP POLICY IF EXISTS session_exercises_select_policy ON session_exercises;
DROP POLICY IF EXISTS session_exercises_insert_policy ON session_exercises;
DROP POLICY IF EXISTS session_exercises_update_policy ON session_exercises;
DROP POLICY IF EXISTS session_exercises_delete_policy ON session_exercises;

DROP POLICY IF EXISTS workout_sessions_select_policy ON workout_sessions;
DROP POLICY IF EXISTS workout_sessions_insert_policy ON workout_sessions;
DROP POLICY IF EXISTS workout_sessions_update_policy ON workout_sessions;
DROP POLICY IF EXISTS workout_sessions_delete_policy ON workout_sessions;

DROP POLICY IF EXISTS template_exercises_select_policy ON template_exercises;
DROP POLICY IF EXISTS template_exercises_insert_policy ON template_exercises;
DROP POLICY IF EXISTS template_exercises_update_policy ON template_exercises;
DROP POLICY IF EXISTS template_exercises_delete_policy ON template_exercises;

DROP POLICY IF EXISTS workout_templates_select_policy ON workout_templates;
DROP POLICY IF EXISTS workout_templates_insert_policy ON workout_templates;
DROP POLICY IF EXISTS workout_templates_update_policy ON workout_templates;
DROP POLICY IF EXISTS workout_templates_delete_policy ON workout_templates;

DROP POLICY IF EXISTS exercises_select_policy ON exercises;
DROP POLICY IF EXISTS exercises_insert_policy ON exercises;
DROP POLICY IF EXISTS exercises_update_policy ON exercises;
DROP POLICY IF EXISTS exercises_delete_policy ON exercises;

-- ============================================================================
-- STEP 2: Drop Triggers
-- ============================================================================

DROP TRIGGER IF EXISTS update_exercise_sets_updated_at ON exercise_sets;
DROP TRIGGER IF EXISTS update_workout_sessions_updated_at ON workout_sessions;
DROP TRIGGER IF EXISTS update_workout_templates_updated_at ON workout_templates;
DROP TRIGGER IF EXISTS update_exercises_updated_at ON exercises;

-- ============================================================================
-- STEP 3: Drop Tables (in reverse dependency order)
-- ============================================================================

-- Drop child tables first (those with foreign keys)
DROP TABLE IF EXISTS exercise_sets CASCADE;
DROP TABLE IF EXISTS session_exercises CASCADE;
DROP TABLE IF EXISTS workout_sessions CASCADE;
DROP TABLE IF EXISTS template_exercises CASCADE;

-- Drop parent tables
DROP TABLE IF EXISTS workout_templates CASCADE;
DROP TABLE IF EXISTS exercises CASCADE;

-- ============================================================================
-- STEP 4: Drop Functions
-- ============================================================================

DROP FUNCTION IF EXISTS update_updated_at_column() CASCADE;

-- ============================================================================
-- STEP 5: Verification
-- ============================================================================

-- Check that all tables are gone
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
  AND table_name IN (
    'exercises',
    'workout_templates',
    'template_exercises',
    'workout_sessions',
    'session_exercises',
    'exercise_sets'
  );

-- If the above query returns no rows, rollback was successful

-- ============================================================================
-- NOTES
-- ============================================================================

-- After running this rollback:
-- 1. All workout data will be permanently deleted
-- 2. User accounts in auth.users will remain (managed by Supabase)
-- 3. You can re-apply migrations to recreate the schema
-- 4. To recreate: Run 001_initial_schema.sql then 002_row_level_security.sql

-- To recreate the schema after rollback:
-- 1. Run: backend/migrations/001_initial_schema.sql
-- 2. Run: backend/migrations/002_row_level_security.sql
-- 3. Verify: python backend/migrations/verify_schema.py
