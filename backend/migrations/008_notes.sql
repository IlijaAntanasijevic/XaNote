-- Migration 008: Add notes
-- Notes for a whole workout and for one exercise in it. Existing RLS policies cover the new columns

ALTER TABLE workout_sessions ADD COLUMN IF NOT EXISTS notes TEXT;
ALTER TABLE session_exercises ADD COLUMN IF NOT EXISTS notes TEXT;
