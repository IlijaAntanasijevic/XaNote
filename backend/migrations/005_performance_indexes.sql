-- Migration: Add performance indexes
-- Description: Creates indexes to optimize query performance for common operations

-- Email confirmations lookup by user_id and confirmed status
-- Optimizes: Login flow email confirmation check
CREATE INDEX IF NOT EXISTS idx_email_confirmations_user_confirmed 
ON email_confirmations(user_id, confirmed);

-- Session history queries by user with ordering
-- Optimizes: Fetching user's workout session history
CREATE INDEX IF NOT EXISTS idx_workout_sessions_user_started_status 
ON workout_sessions(user_id, started_at DESC, status);

-- Session exercise lookups
-- Optimizes: Joining sessions with exercises
CREATE INDEX IF NOT EXISTS idx_session_exercises_session_exercise 
ON session_exercises(session_id, exercise_id);

-- Exercise sets covering index
-- Optimizes: Fetching all set data for a session exercise
CREATE INDEX IF NOT EXISTS idx_exercise_sets_session_exercise_covering 
ON exercise_sets(session_exercise_id, set_number, weight, reps);

COMMENT ON INDEX idx_email_confirmations_user_confirmed IS 'Optimizes email confirmation status lookups during login';
COMMENT ON INDEX idx_workout_sessions_user_started_status IS 'Optimizes session history queries with ordering';
COMMENT ON INDEX idx_session_exercises_session_exercise IS 'Optimizes session-exercise joins';
COMMENT ON INDEX idx_exercise_sets_session_exercise_covering IS 'Covering index for exercise set queries';
