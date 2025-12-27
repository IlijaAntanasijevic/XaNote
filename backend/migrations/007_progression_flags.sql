-- Migration 007: Add progression flag columns to session_exercises table
-- This migration adds suggested_weight and progression_reason columns to support workout progression tracking

-- Add progression tracking columns to session_exercises table
ALTER TABLE session_exercises 
ADD COLUMN IF NOT EXISTS suggested_weight DECIMAL(6,2),
ADD COLUMN IF NOT EXISTS progression_reason TEXT;

-- Add index for progression queries
CREATE INDEX IF NOT EXISTS idx_session_exercises_needs_progression 
ON session_exercises(needs_progression) 
WHERE needs_progression = TRUE;

-- Add comments for documentation
COMMENT ON COLUMN session_exercises.needs_progression IS 'Flag indicating if this exercise should have weight increased in next session';
COMMENT ON COLUMN session_exercises.suggested_weight IS 'Suggested weight for next session when needs_progression is true';
COMMENT ON COLUMN session_exercises.progression_reason IS 'Reason for progression suggestion (e.g., "completed all reps", "user requested")';